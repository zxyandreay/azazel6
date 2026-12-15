"""Bounded optional PortableKit comparison; never replaces the strict AOT probe."""
import argparse
import hashlib
import json
import os
import re
import struct
from pathlib import Path
import subprocess
import sys
import time

from analyze import ROOT, local_output
from elf import load_profile, validate
from run_probe import run_mounted


def checked_source(source):
    expected = json.loads((ROOT / "dependencies.json").read_text())["portablekit"]["revision"]
    actual = subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"], text=True).strip()
    dirty = subprocess.check_output(["git", "-C", str(source), "status", "--porcelain"], text=True).strip()
    if actual != expected or dirty:
        raise ValueError("PortableKit must be the unmodified pinned revision; checkout left untouched")
    return actual


def probe_environment(output, build=None, trace_mpeg=False):
    # Do not inherit upstream diagnostic switches, acceleration or user settings.
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith(("AZAZEL6_EVAL_", "PSPRECOMP_"))}
    for name in ("STRICT_HLE", "NO_RENDER", "NO_AUDIO", "NO_BUSY_CLOCK"):
        env["AZAZEL6_EVAL_" + name] = "1"
    env["AZAZEL6_EVAL_FAST_LOADING"] = "0"
    env["AZAZEL6_EVAL_LIST_STUBS"] = "1"
    env["AZAZEL6_EVAL_DATA_DIR"] = str(output)
    if trace_mpeg:
        env["AZAZEL6_EVAL_TRACE_MPEG"] = "1"
    env["PSPRECOMP_TRACE_ON_ERROR"] = "1"
    env["PSPRECOMP_HLE_HISTOGRAM"] = "1"
    if build is not None:
        # PortableKit places pinned FFmpeg DLLs in bin/, beside bin/Release/.
        env["PATH"] = str(build / "bin") + os.pathsep + env.get("PATH", "")
    return env


def checked_input_plan(path):
    """Admit a small private sequence of bounded virtual-pad taps."""
    path = local_output(path)
    if not path.is_file() or path.stat().st_size > 4096:
        raise ValueError("Input plan is missing or exceeds 4096 bytes")
    actions = []
    previous_frame = -1
    for line in path.read_text(encoding="ascii").splitlines():
        match = re.fullmatch(r"([0-9]{1,5}) (start|a|b|dpup|dpdown|dpleft|dpright)", line)
        if match is None:
            raise ValueError("Input plan has an unsupported action")
        frame = int(match.group(1))
        if frame <= previous_frame or frame > 30000 or len(actions) >= 32:
            raise ValueError("Input plan frames must increase within a 32-step, 30000-frame bound")
        actions.append(f"{frame}:pad {match.group(2)} 4")
        previous_frame = frame
    if not actions:
        raise ValueError("Input plan is empty")
    return ";".join(actions)


def validate_media(path, profile, deadline):
    """Preflight the exact disc before creating output or starting the guest."""
    if path.stat().st_size != profile['media']['size']:
        raise ValueError('Unsupported ISO size')
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''):
            if time.monotonic() >= deadline:
                raise ValueError('ISO preflight validation timed out')
            digest.update(block)
    if digest.hexdigest() != profile['media']['sha256']:
        raise ValueError('Unsupported ISO SHA-256')
    return digest.hexdigest()


def summarize_bmp(path):
    """Count RGB pixels from a bounded uncompressed renderer capture."""
    if not path.exists():
        return {"status": "unavailable"}
    if path.stat().st_size > 16 * 1024 * 1024:
        return {"status": "invalid"}
    data = path.read_bytes()
    if len(data) < 54 or data[:2] != b"BM":
        return {"status": "invalid"}
    offset = struct.unpack_from('<I', data, 10)[0]
    dib = struct.unpack_from('<I', data, 14)[0]
    width, height = struct.unpack_from('<ii', data, 18)
    planes, bits = struct.unpack_from('<HH', data, 26)
    compression = struct.unpack_from('<I', data, 30)[0]
    if dib < 40 or not (0 < width <= 4096 and 0 < abs(height) <= 4096) or planes != 1 or bits not in (24, 32) or compression:
        return {"status": "invalid"}
    pixel_bytes = bits // 8
    stride = (width * pixel_bytes + 3) & ~3
    if offset < 54 or offset + stride * abs(height) != len(data):
        return {"status": "invalid"}
    nonblack = 0
    for row in range(abs(height)):
        start = offset + row * stride
        nonblack += sum(any(data[start + x * pixel_bytes:start + x * pixel_bytes + 3]) for x in range(width))
    return {"status": "captured", "width": width, "height": abs(height), "nonblack_pixels": nonblack,
            "sha256": hashlib.sha256(data).hexdigest(), "scope": "Diagnostic Vulkan target; no title or gameplay inference"}


def aot_execution_counters(trace):
    """Accept measured native function counters and interpreter fallback."""
    if len(trace) > 8 * 1024 * 1024:
        raise ValueError("Execution trace exceeds the counter parsing budget")
    matches = re.findall(r"^native_aot_entry_calls=(\d+) interpreter_instructions=(\d+)$", trace, re.M)
    linked = re.findall(r"^Exact input admitted; .* hybrid diagnostic entry_aot_linked=([01])$", trace, re.M)
    if len(matches) != 1 or len(linked) != 1:
        raise ValueError("Expected exactly one hybrid execution counter and admission marker")
    native, interpreted = map(int, matches[0])
    if native and linked[0] != "1":
        raise ValueError("AOT invocation disagrees with linked entry status")
    result = {"entry_linked": linked[0] == "1", "native_entry_calls": native,
              "interpreter_instructions": interpreted}
    hot = re.findall(r"^native_hot_aot_calls=(\d+)$", trace, re.M)
    if len(hot) > 1:
        raise ValueError("Expected at most one native hot-function counter")
    if hot:
        result["native_hot_calls"] = int(hot[0])
    return result


def clear_packet(trace, expected_sha):
    """Parse one bounded failed-list observation; never infer missing words."""
    if len(trace) > 8 * 1024 * 1024 or re.findall(r"^input_sha256=(\w+)$", trace, re.M) != [expected_sha]:
        raise ValueError("Expected one exact-input trace fingerprint within the size budget")
    headers = re.findall(r"^ge_clear_vertices=(\d+) address=(0x[0-9A-Fa-f]{8})$", trace, re.M)
    leases = re.findall(r"^ge_list=\d+ begin=(0x[0-9A-Fa-f]{8}) end=(0x[0-9A-Fa-f]{8}) pc=0x[0-9A-Fa-f]{8} commands=\d+ status=4$", trace, re.M)
    if len(headers) != 1 or len(leases) != 1:
        raise ValueError("Expected one failed list and one complete clear vertex observation")
    count, address = int(headers[0][0]), int(headers[0][1], 16)
    begin, end = (int(v, 16) for v in leases[0])
    if not (0 < count <= 64 and count % 2 == 0 and not ((address | begin | end) & 3)
            and 0x08000000 <= begin <= address < address + count * 12 <= end <= 0x0A000000):
        raise ValueError("Clear observation is outside its bounded canonical list lease")
    words = re.findall(r"^ge_vertex_word=(0x[0-9A-Fa-f]{8}) value=(0x[0-9A-Fa-f]{8})$", trace, re.M)
    if len(words) != count * 3 or any(int(at, 16) != address + i * 4 for i, (at, _) in enumerate(words)):
        raise ValueError("Clear observation is truncated, duplicated or noncontiguous")
    return f"AZAZEL6_CLEAR_V1 {count}\n" + "\n".join(str(int(word, 16)) for _, word in words) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["build", "run", "render-game", "decode-clear", "render-test"])
    p.add_argument("input", nargs="?", type=Path)
    p.add_argument("--source", type=Path, default=ROOT / "local/deps/portablekit")
    p.add_argument("--build", type=Path, default=ROOT / "local/build/portablekit-probe")
    p.add_argument("--output", type=Path, default=ROOT / "local/portablekit-probe")
    p.add_argument("--trace", type=Path, help="Local native execution.log for decode-clear")
    p.add_argument("--iso", type=Path, help="Exact read-only ULUS10466 disc for a bounded run")
    p.add_argument("--ffmpeg", choices=["OFF", "system", "bundled"], default="OFF",
                   help="Build-only real decoder selection; default OFF")
    p.add_argument("--renderer", action="store_true", help="Build-only Vulkan renderer selection")
    p.add_argument("--aot-source", type=Path, help="Build-only local output from portablekit_aot.py")
    p.add_argument("--require-aot", action="store_true", help="Require measured native entry execution and interpreter fallback")
    p.add_argument("--require-hot-aot", action="store_true",
                   help="Also require measured execution of the reviewed hot Tekken function")
    p.add_argument("--trace-mpeg", action="store_true", help="Trace movie calls in a bounded exact-ISO rendered run")
    p.add_argument("--capture-every", type=int, choices=[60, 120, 600, 1800],
                   help="Capture every N presented game frames during bounded rendering")
    p.add_argument("--live-input", action="store_true",
                   help="Read appended virtual-pad actions from the private output input-live.txt")
    p.add_argument("--input-plan", type=Path,
                   help="Private local file of ascending 'frame button' taps for bounded game navigation")
    p.add_argument("--press-start-frame", type=int, choices=[600, 840, 6000, 7200],
                   help="Press virtual Start at the named frame")
    p.add_argument("--press-second-start-frame", type=int, choices=[900, 960, 1020],
                   help="Press virtual Start again inside the observed title-prompt window")
    p.add_argument("--press-cross-frame", type=int, choices=[600, 900, 6000, 7200],
                   help="Press virtual Cross at the named frame")
    p.add_argument("--hold-frames", type=int, choices=[4, 120], default=4,
                   help="Virtual button hold length in presented frames; default 4")
    p.add_argument("--dispatches", type=int, choices=[100000, 250000, 1000000, 2000000, 3000000, 4000000, 6000000], default=100000,
                   help="Bounded visual dispatch budget; default 100000")
    args = p.parse_args(argv)
    if args.iso is not None and args.action not in ("run", "render-game"):
        raise ValueError("--iso is only valid for a game run")
    if args.action == "render-game" and args.iso is None:
        raise ValueError("Game rendering requires exact ISO")
    if args.require_aot and (args.action not in ("run", "render-game") or args.iso is None):
        raise ValueError("--require-aot needs a bounded exact-ISO game run")
    if args.require_hot_aot and not args.require_aot:
        raise ValueError("--require-hot-aot also needs --require-aot")
    if args.trace_mpeg and (args.action != "render-game" or args.iso is None):
        raise ValueError("--trace-mpeg needs a bounded exact-ISO rendered game run")
    if args.capture_every is not None and (args.action != "render-game" or args.iso is None):
        raise ValueError("--capture-every needs a bounded exact-ISO rendered game run")
    if args.live_input and (args.action != "render-game" or args.iso is None):
        raise ValueError("--live-input needs a bounded exact-ISO rendered game run")
    if args.input_plan is not None and (args.action != "render-game" or args.iso is None):
        raise ValueError("--input-plan needs a bounded exact-ISO rendered game run")
    if args.input_plan is not None and (args.press_start_frame is not None or
                                        args.press_second_start_frame is not None or
                                        args.press_cross_frame is not None):
        raise ValueError("--input-plan cannot be combined with fixed button taps")
    if args.press_start_frame is not None and (args.action != "render-game" or args.iso is None):
        raise ValueError("--press-start-frame needs a bounded exact-ISO rendered game run")
    if args.press_second_start_frame is not None and (
            args.press_start_frame is None or args.press_second_start_frame <= args.press_start_frame):
        raise ValueError("--press-second-start-frame needs an earlier first Start tap")
    if args.press_cross_frame is not None and (args.action != "render-game" or args.iso is None):
        raise ValueError("--press-cross-frame needs a bounded exact-ISO rendered game run")
    if args.hold_frames != 4 and args.press_start_frame is None and args.press_cross_frame is None:
        raise ValueError("--hold-frames needs a bounded virtual button press")
    if args.ffmpeg != "OFF" and args.action != "build":
        raise ValueError("--ffmpeg is only valid for build")
    if args.renderer and args.action != "build":
        raise ValueError("--renderer is only valid for build")
    if args.aot_source is not None and args.action != "build":
        raise ValueError("--aot-source is only valid for build")
    if args.dispatches != 100000 and args.action != "render-game":
        raise ValueError("--dispatches is only valid for game rendering")
    profile = load_profile(ROOT / "profiles/tekken6/config/profile.json")
    if args.action in ("run", "render-game", "decode-clear"):
        if args.input is None:
            raise ValueError("Run requires an exact supported executable")
        validate(args.input, profile)
    validation_deadline = time.monotonic() + 240 if args.iso else None
    media_sha = validate_media(args.iso, profile, validation_deadline) if args.iso else None
    input_script = checked_input_plan(args.input_plan) if args.input_plan is not None else None
    revision = checked_source(args.source)
    build = local_output(args.build)
    if args.action == "build":
        aot_source = local_output(args.aot_source) if args.aot_source is not None else ""
        if aot_source and not aot_source.is_file():
            raise ValueError("Generated AOT source is missing")
        subprocess.run(["cmake", "-S", str(ROOT / "profiles/tekken6/portablekit"), "-B", str(build),
                        "-DAZAZEL6_PORTABLEKIT_SOURCE=" + str(args.source.resolve()),
                        "-DAZAZEL6_PORTABLEKIT_FFMPEG=" + args.ffmpeg,
                        "-DAZAZEL6_PORTABLEKIT_RENDERER=" + ("ON" if args.renderer else "OFF"),
                        "-DAZAZEL6_PORTABLEKIT_AOT_SOURCE=" + str(aot_source)], check=True)
        subprocess.run(["cmake", "--build", str(build), "--config", "Release", "--parallel", "2",
                        "--target", "azazel6_portablekit_probe", "azazel6_portablekit_bootstrap_tests",
                        "azazel6_portablekit_clock_tests", "azazel6_portablekit_wakeup_tests"], check=True)
        subprocess.run(["ctest", "--test-dir", str(build), "-C", "Release", "-R",
                        "^portablekit_(bootstrap|clock|ge|wakeup)_compatibility$", "--output-on-failure",
                        "--timeout", "30"], env=probe_environment(build, build), check=True)
        return 0
    output = local_output(args.output)
    packet = None
    if args.action == "decode-clear":
        if args.trace is None:
            raise ValueError("decode-clear requires a native trace")
        trace = local_output(args.trace)
        if trace.stat().st_size > 8 * 1024 * 1024:
            raise ValueError("Trace exceeds size budget")
        packet = clear_packet(trace.read_text(), load_profile(ROOT / "profiles/tekken6/config/profile.json")["executable"]["sha256"])
    output.mkdir(parents=True, exist_ok=False)
    executable = build / ("bin/Release/azazel6_portablekit_probe.exe" if sys.platform == "win32"
                          else "bin/azazel6_portablekit_probe")
    if args.action == "render-test":
        env = probe_environment(output, build)
        del env["AZAZEL6_EVAL_NO_RENDER"]
        result = {"scope": "SYNTHETIC Vulkan GE readback only; no game execution",
                  "portablekit_revision": revision, "timeout_seconds": 30, "status": "failed"}
        with (output / "renderer.log").open("w", encoding="utf-8") as log:
            try:
                run = subprocess.run([str(executable), "--test-renderer"], env=env,
                                     stdout=log, stderr=subprocess.STDOUT, timeout=30)
                result["returncode"] = run.returncode
                if run.returncode == 0:
                    result["status"] = "synthetic_contract_passed"
            except subprocess.TimeoutExpired:
                result["status"] = "timeout"
        (output / "renderer.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result))
        return 0 if result["status"] == "synthetic_contract_passed" else 1
    if packet is not None:
        packet_path = output / "clear.packet"
        packet_path.write_text(packet)
        run = subprocess.run([str(executable), str(args.input.resolve()), "--decode-clear", str(packet_path)],
                             env=probe_environment(output, build), capture_output=True, text=True, timeout=15, check=True)
        result = json.loads(run.stdout)
        result["portablekit_revision"] = revision
        (output / "vertices.json").write_text(json.dumps(result, indent=2) + "\n")
        print(f"Decoded {len(result['vertices'])} vertices; no drawing or GE completion: {output / 'vertices.json'}")
        return 0
    result = {"scope": ("UNVERIFIED game Vulkan diagnostic, not title or native AOT milestone evidence"
                         if args.action == "render-game" else
                         "UNVERIFIED upstream compatibility experiment, not native AOT milestone evidence"),
              "portablekit_revision": revision,
              "timeout_seconds": (840 if args.dispatches == 6000000 else
                                  480 if args.dispatches == 4000000 else
                                  360 if args.dispatches == 3000000 else
                                  240 if args.dispatches == 2000000 else
                                  120 if args.dispatches == 1000000 else 30) if args.action == "render-game" else 15,
              "max_dispatches": args.dispatches if args.action == "render-game" else 100000,
              "status": "failed"}
    command = [str(executable), str(args.input.resolve()), str(output)]
    if args.iso:
        command.extend(["--iso", str(args.iso.resolve()), "--media-gate", "stdin"])
        result.update(media_sha256=media_sha, media_validation_timeout_seconds=240)
    capture = output / "game-frame.bmp"
    if args.action == "render-game":
        capture = local_output(capture)
        command.extend(["--capture-game-frame", str(capture), "--dispatches", str(args.dispatches)])
        env = probe_environment(output, build, trace_mpeg=args.trace_mpeg)
        del env["AZAZEL6_EVAL_NO_RENDER"]
        if args.capture_every is not None:
            timeline_dir = output / "frames"
            timeline_dir.mkdir()
            env["AZAZEL6_EVAL_SCREENSHOT_DIR"] = str(timeline_dir)
            env["AZAZEL6_EVAL_SCREENSHOT_EVERY"] = str(args.capture_every)
        scripted_presses = []
        if args.press_start_frame is not None:
            scripted_presses.append(f"{args.press_start_frame}:pad start {args.hold_frames}")
        if args.press_second_start_frame is not None:
            scripted_presses.append(f"{args.press_second_start_frame}:pad start {args.hold_frames}")
        if args.press_cross_frame is not None:
            scripted_presses.append(f"{args.press_cross_frame}:pad a {args.hold_frames}")
        if scripted_presses:
            env["AZAZEL6_EVAL_INPUT_SCRIPT"] = ";".join(scripted_presses)
            env["AZAZEL6_EVAL_TRACE_PAD"] = "1"
        if input_script is not None:
            env["AZAZEL6_EVAL_INPUT_SCRIPT"] = input_script
            env["AZAZEL6_EVAL_TRACE_PAD"] = "1"
        if args.live_input:
            live_path = output / "input-live.txt"
            live_path.write_text("")
            env["AZAZEL6_EVAL_INPUT_LIVE"] = str(live_path)
            env["AZAZEL6_EVAL_TRACE_PAD"] = "1"
    else:
        env = probe_environment(output, build)
    with (output / "execution.log").open("w", encoding="utf-8") as log:
        try:
            if args.iso:
                code, timeout_phase = run_mounted(command, log, validation_deadline,
                                                  execution_seconds=result["timeout_seconds"], env=env)
            else:
                code = subprocess.run(command, env=env, stdout=log,
                                      stderr=subprocess.STDOUT, timeout=15).returncode
                timeout_phase = None
            if timeout_phase:
                result.update(status="timeout", timeout_phase=timeout_phase)
            else:
                result["returncode"] = code
            if code == 3:
                result["status"] = "research_boundary"
            elif code == 0xC0000005:
                result["status"] = "host_access_violation"
            elif code != 0:
                result["status"] = "host_failure"
        except subprocess.TimeoutExpired:
            result["status"] = "timeout"
    if args.action == "render-game":
        result["frame"] = summarize_bmp(capture) if "returncode" in result else {"status": "unavailable"}
        if args.capture_every is not None:
            result["frame_timeline"] = [
                {"presented_frame": int(path.stem.removeprefix("frame_")), **summarize_bmp(path)}
                for path in sorted(timeline_dir.glob("frame_*.bmp"),
                                   key=lambda p: int(p.stem.removeprefix("frame_")))
                if path.stem.removeprefix("frame_").isdigit()
            ]
    if "returncode" in result:
        trace = (output / "execution.log").read_text(encoding="utf-8", errors="replace")
        if "native_aot_entry_calls=" in trace or args.require_aot:
            try:
                result["execution"] = aot_execution_counters(trace)
            except ValueError as error:
                result["aot_evidence_error"] = str(error)
                if args.require_aot and result["status"] == "research_boundary":
                    result["status"] = "invalid_aot_evidence"
            else:
                if (result["execution"]["native_entry_calls"] > 0 and
                        result["execution"]["interpreter_instructions"] > 0 and
                        result["status"] == "research_boundary"):
                    if args.require_hot_aot and result["execution"].get("native_hot_calls", 0) == 0:
                        result["status"] = "missing_hot_aot_execution"
                    elif result["execution"].get("native_hot_calls", 0) > 0:
                        result["scope"] = "VERIFIED Windows native Tekken entry and hot-function AOT plus interpreter fallback; no Android claim"
                    else:
                        result["scope"] = "VERIFIED Windows native Tekken entry AOT plus interpreter fallback; no Android claim"
                elif args.require_aot and result["status"] == "research_boundary":
                    result["status"] = "missing_hybrid_execution"
    (output / "execution.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))
    return 0 if result["status"] == "research_boundary" else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"portablekit_probe: {error}", file=sys.stderr)
        sys.exit(1)

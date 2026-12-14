"""Generate a reviewed Tekken 6 function subset for PortableKit hybrid runs."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from analyze import ROOT, local_output
from elf import ValidationError, load_profile, validate
from entry_cfg import discover_entry
from portablekit_probe import checked_source

ENTRY = 0x08804124
ENTRY_SIZE = 0x114
HOT = 0x08AA2AE0
HOT_SIZE = 0xE0


def checked_entry(elf):
    cfg = discover_entry(elf, max_instructions=256)
    if elf.entry != ENTRY or cfg["ranges"] != [[ENTRY, ENTRY_SIZE]] or cfg["instruction_words"] != 69:
        raise ValidationError("Entry CFG differs from the reviewed exact-EBOOT function")
    if len(cfg["instruction_addresses"]) != 56 or not set(cfg["instruction_addresses"]).issubset(
            range(ENTRY, ENTRY + ENTRY_SIZE, 4)):
        raise ValidationError("Entry CFG control PCs differ from the reviewed function")
    return cfg


def checked_hot(elf):
    """Admit the complete observed hot function, including prologue and return."""
    cfg = discover_entry(elf, max_instructions=256, entry=HOT)
    if (cfg["ranges"] != [[HOT, HOT_SIZE]] or cfg["instruction_words"] != 56 or
            len(cfg["instruction_addresses"]) != 50 or
            cfg["calls"] != {0x08AA2B84: 0x08B88E08} or
            cfg["external_boundaries"] or cfg["break_traps"]):
        raise ValidationError("Hot function CFG differs from the reviewed exact-EBOOT function")
    return cfg


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--compiler", type=Path, required=True, help="psp_recomp from the pinned PortableKit build")
    parser.add_argument("--source", type=Path, default=ROOT / "local/deps/portablekit")
    parser.add_argument("--output", type=Path, default=ROOT / "local/portablekit-hybrid")
    parser.add_argument("--hot-loop", action="store_true",
                        help="Also compile the reviewed 0x08AA2AE0 hot function")
    args = parser.parse_args(argv)

    # Complete both checks before writing any output or invoking code generation.
    revision = checked_source(args.source)
    profile = load_profile(ROOT / "profiles/tekken6/config/profile.json")
    elf = validate(args.input, profile)
    cfg = checked_entry(elf)
    hot_cfg = checked_hot(elf) if args.hot_loop else None
    output = local_output(args.output)
    if output.exists() and any(output.iterdir()):
        raise ValidationError("AOT output directory must be empty; choose a fresh local/ path")
    compiler = args.compiler.resolve(strict=True)
    output.mkdir(parents=True, exist_ok=True)
    csv = output / "functions.csv"
    generated = output / "generated_entry.cpp"
    rows = "name,address,size\nTekken6Entry,0x08804124,0x114\n"
    if hot_cfg is not None:
        rows += "Tekken6Hot,0x08AA2AE0,0xE0\n"
    csv.write_text(rows, encoding="ascii")
    with (output / "generation.log").open("w", encoding="utf-8") as log:
        run = subprocess.run([str(compiler), str(args.input.resolve()), str(csv), str(generated)],
                             stdout=log, stderr=subprocess.STDOUT, timeout=300)
    if run.returncode:
        raise ValidationError("Pinned recompiler failed; inspect local generation.log")
    source = generated.read_text(encoding="utf-8")
    # This generated routine has only the compiler's unreachable-entry guard.
    if re.findall(r"rt\.unsupported\([^;]+;", source) != [
            'rt.unsupported(ctx.pc, 0u, "invalid internal function entry");'] * (2 if hot_cfg else 1):
        raise ValidationError("Generated entry contains a new unsupported instruction")
    registrations = re.findall(r"runtime\.register_function\((0x[0-9A-Fa-f]+)u, &Tekken6Entry,", source)
    if {int(pc, 16) for pc in registrations} != set(cfg["instruction_addresses"]):
        raise ValidationError("Generated entry registration differs from the reviewed CFG")
    if hot_cfg is not None:
        hot_registrations = re.findall(
            r"runtime\.register_function\((0x[0-9A-Fa-f]+)u, &Tekken6Hot,", source)
        if {int(pc, 16) for pc in hot_registrations} != set(hot_cfg["instruction_addresses"]):
            raise ValidationError("Generated hot-function registration differs from the reviewed CFG")
    report = {"scope": "Exact-input reviewed-function AOT generation; execution requires a hybrid run",
              "portablekit_revision": revision, "executable_sha256": profile["executable"]["sha256"],
              "compiler_sha256": hashlib.sha256(compiler.read_bytes()).hexdigest(),
              "entry": f"0x{ENTRY:08X}", "function_bytes": ENTRY_SIZE,
              "registered_entry_pcs": len(registrations),
              "generated_source_sha256": hashlib.sha256(generated.read_bytes()).hexdigest()}
    if hot_cfg is not None:
        report["hot_loop"] = {"address": f"0x{HOT:08X}", "function_bytes": HOT_SIZE,
                              "registered_entry_pcs": len(hot_registrations)}
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        print(f"portablekit_aot: {error}", file=sys.stderr)
        sys.exit(1)

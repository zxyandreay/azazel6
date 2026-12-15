# Setup and reproducible builds

Requirements: Git, Python 3.10+, CMake 3.22+, C++20. Windows was tested with Visual
Studio 2022 Build Tools/MSVC 19.43.34809, Windows SDK 10.0.26100.0 and Python 3.14.4.
Linux uses GCC/Clang and CMake; CI is Ubuntu 24.04/Python 3.12. No Python packages
are needed. Run commands from the repository root.

## Native framework and tests

```sh
python tools/framework.py fetch
python tools/framework.py build
python tools/framework.py test
python -m unittest discover -s tests -v
cmake -S . -B local/build/native
cmake --build local/build/native --config Release --parallel 2
ctest --test-dir local/build/native -C Release --output-on-failure
```

The framework helper configures `-DPSPRECOMP_PROFILE=`. Its source defaults to
`local/deps/yakumo`; `--source` can select another clean checkout at the locked
commit. Existing mismatched/dirty checkouts are refused, not reset. The source lock
is an exact Git commit; generated reports also record tool binary SHA-256 values.
For one integrated build use `-DAZAZEL6_FRAMEWORK=ON` with the root CMake project.

Windows multi-config tools are in `local/build/framework/Release`. On Linux
single-config tools are directly in `local/build/framework`; add
`-DCMAKE_BUILD_TYPE=Release` to a manual configure when desired. Builds use at most
two jobs. In the restricted Windows agent sandbox, MSBuild stalled at its first
custom rule; ordinary authorized native execution resolved this. It was not a
source/build-system defect.

## Local game analysis and generation

Place your decrypted ULUS10466 EBOOT at `local/game/EBOOT.BIN` (or pass its existing
path). Expected size/hash and format are in the profile. Never rename an encrypted
file or ISO and assume it is decrypted.

```sh
python tools/analyze.py local/game/EBOOT.BIN
python tools/analyze.py local/game/EBOOT.BIN --tools-dir local/build/framework/Release --output local/analysis/full --generate
```

On Linux remove `/Release`. Outputs include `report.json`, raw upstream JSON/CSV,
logs and `generated/`. The profile module/import report supplements the raw upstream
section-based report. Generation defaults to a 300-second subprocess timeout. A
failed stage records an error and completed stages in `report.json`. Use a fresh
`--output` directory for a new generation; a nonempty generated directory is refused
to prevent stale units entering a later build. No tool downloads game data.

The 1,015-unit exploratory corpus has not been fully compiled and has known
code/data/import limitations. Do not interpret generation success as a game build.

## Bounded native entry probe

```sh
python tools/entry_probe.py local/game/EBOOT.BIN --tools-dir local/build/framework/Release
cmake -S . -B local/build/probe -DAZAZEL6_FRAMEWORK=ON -DAZAZEL6_ENTRY_DIR=local/entry-probe -DBUILD_TESTING=OFF
cmake --build local/build/probe --config Release --target azazel6_entry_probe --parallel 2
python tools/run_probe.py local/game/EBOOT.BIN --binary local/build/probe/profiles/tekken6/Release/azazel6_entry_probe.exe
```

For faster coverage iterations, configure with `-DAZAZEL6_PROBE_FAST_BUILD=ON`.
This disables optimization only for the research probe; the default remains
optimized, and kernel tests/framework settings are unchanged. Generation uses a
[validated static registration table](../research/aot-registration.md) to keep
host stack use bounded even without optimization.

On Linux remove `/Release` and `.exe`. The generator discovers a bounded startup
control-flow graph, follows both branch paths and call continuations, and excludes
callees. Unsupported indirect transfers and invalid delay slots fail closed. The
current coverage and execution boundary are recorded in
[progress](../project/progress.md). Regenerate
older probe outputs: the current host requires generated `imports.cpp` wrappers.
The native process
returns 3 at a research boundary; the runner records it and returns 0 only to mark
the experiment as completed. Inspect `execution.log` and `execution.json`; this is
never a game-boot success. With `--iso`, the runner gives image preflight and
the native mount a shared 240-second budget. The child signals a successful
mount and waits for a one-byte grant before loading or dispatching the guest.
The runner limits the subsequent native execution to 15 seconds, the
host to 524288 dispatches, and interpreter fallback is explicitly disabled. The two
[settings services](../research/startup-imports.md) and bounded
[dormant thread creation/deletion](../research/dormant-threads.md) are implemented;
StartThread and exit support bounded priority scheduling, with owned event-flag
waits and bounded idle display events. General timeouts and active timers remain
unimplemented. Dispatch exhaustion, uncovered code and rejected
SDK versions are experiment failures, not completed research boundaries.


## Inspect the next uncovered startup helper (no game output committed)

The inspector reuses the strict profile fingerprint and conservative entry CFG
scanner without changing `startup.json` or authorizing AOT execution. Select
the next address from the actual probe stop and the
[research record](../research/startup-indirect-2026-10-22.md). For example,
audit a helper already covered by the current profile with:

```sh
python tools/inspect_root.py local/game/EBOOT.BIN --root 0x08ACD010 --inspect-existing-root
```

The report is written to ignored
`local/root-inspection/root-08ACD010.json`. It records the first eight
file-backed instruction words for **local** reverse-engineering, bounded
discovered ranges, direct call candidates, and any unsupported indirect-control
boundary. A nonzero exit (2) indicates a CFG boundary requiring manual review;
it does **not** silently permit unknown control flow. If new targets are
investigated, validate their byte and indirect-call ownership before updating
the startup profile and regenerating the probe. Static discovery, even when
successful, is not proof of native execution or gameplay. Never commit the raw
report or game-derived code. Synthetic inspector regressions live in
`tests/test_inspect_root.py` and run with the existing Python suite.

## Optional Windows hybrid AOT checkpoint

This isolated profile links a reviewed Tekken entry function into pinned
PortableKit while retaining its interpreter fallback and shared PSP/ISO/media/
Vulkan host. A second reviewed hot function is opt-in. The primary Yakumo probe
remains separate. The compiler must be
the `psp_recomp.exe` built from the pinned PortableKit checkout. Supply the
exact EBOOT and ISO locally; the commands below keep generated source, game
captures and outputs in ignored `local/` paths. Choose fresh output paths on
subsequent runs.

```powershell
python tools/portablekit_aot.py local/game/EBOOT.BIN --compiler local/build/portablekit-probe/portablekit/Release/psp_recomp.exe --output local/portablekit-hybrid-entry
python tools/portablekit_probe.py build --build local/build/portablekit-vulkan --renderer --ffmpeg bundled --aot-source local/portablekit-hybrid-entry/generated_entry.cpp
python tools/portablekit_probe.py render-game local/game/EBOOT.BIN --iso "<exact user-supplied ISO>" --build local/build/portablekit-vulkan --output local/portablekit-hybrid-run --require-aot
```

The build requires the local SDL3, Vulkan and glslang paths described in
[PortableKit reuse](../research/portablekit.md). The generator refuses a changed
entry CFG or nonempty output, and CMake checks the local source against its
exact-input report and source pin. `--require-aot` fails unless the native
entry wrapper and interpreter both execute in the bounded real-input run.
The result JSON distinguishes the AOT counter, fallback instruction count and
Vulkan capture. See [the measured checkpoint](../research/hybrid-aot-portablekit-2026-11-21.md).
To compile the second reviewed 224-byte function, regenerate into a fresh
ignored output directory with `--hot-loop`, point `--aot-source` at that
directory's `generated_entry.cpp`, and add `--require-hot-aot` alongside
`--require-aot` to the bounded exact-ISO run. The generator checks the full
function CFG and both registration sets; the runner requires a separate
native hot-call counter. See [the measured two-function continuation](../research/hot-aot-vtimer-read-2026-12-12.md).
For a bounded movie-call trace, add `--trace-mpeg --dispatches 250000`,
`--trace-mpeg --dispatches 1000000`, or
`--trace-mpeg --dispatches 2000000`, or
`--trace-mpeg --dispatches 3000000`, or
`--trace-mpeg --dispatches 4000000`, or
`--trace-mpeg --dispatches 6000000` to an
exact-ISO `render-game` command with a fresh local output path. The switch is
rejected for other actions. The 1, 2, 3 and 4 million-dispatch options have
120-, 240-, 360- and 480-second host execution deadlines; the 6-million option
has an 840-second deadline. The first attempt stalled
before the media-validation marker because the Windows FFmpeg DLLs were only in `bin/`.
The profile build now copies the pinned DLLs beside the executable. See
[the shared current-PTS continuation](../research/movie-player-bridge-2026-12-03.md).

For a private frame timeline, add `--capture-every 600` (or `1800`) to a
bounded exact-ISO `render-game` run. The runner enables pinned PortableKit's
game-target capture hook and summarizes the BMPs in `execution.json`; all
captures stay under the ignored local output directory. See
[the measured timeline](../research/frame-timeline-2026-12-14.md).

For bounded controller diagnostics, `--press-start-frame 600` or
`--press-cross-frame 900` injects a four-frame virtual pad tap at a presented
frame. `--press-second-start-frame 960` follows a first Start tap inside the
observed title-prompt window; `--hold-frames 120` is an explicit longer hold.
Add `--capture-every 120` to inspect the response. For a reproducible private
sequence, put ascending `frame button` lines in a file under `local/`, such
as `600 start` and `960 start`, then pass `--input-plan local/plan.txt`. The
runner accepts at most 32 four-frame taps within 30,000 frames and limits
buttons to Start, Cross (`a`), Circle (`b`) and the four D-pad directions.
`--live-input` also creates an ignored
`input-live.txt` in the output directory; append lines such as
`0:pad start 4` using **LF-only** line endings while the bounded run is active.
These options require an exact-ISO rendered run. The runner logs the renderer
pad and the profile's checked guest controller sample when tracing is active.
See [controlled Arcade Battle evidence](../research/arcade-battle-windows-2026-12-15.md).

The Windows bundled FFmpeg probe keeps `avcodec-61.dll`, `avutil-59.dll` and
`swresample-5.dll` beside `bin/Release/azazel6_portablekit_probe.exe` after
each build. No `avcodec-59.dll` is used by the pinned FFmpeg 7.1.5 build. If a
DLL dialog appears, rebuild the target and verify these three files beside
the executable. The build wrapper also sets the runtime path for CTest.

## Android cross-compilation

The native probe accepts optional `--iso <local image>` through `tools/run_probe.py`.
The image must match the profile's separate media fingerprint; its decrypted
EBOOT must still match the executable fingerprint. The native provider checks
ISO/SFO structure before guest execution. No image is downloaded, extracted or
modified. Omission retains the empty-drive timeout behavior. See
[media admission and observed results](../research/local-media-continuation.md).

For grouped disassembly, references and optional decompilation, use the
[local Ghidra/Allegrex evidence workflow](../research/reverse-engineering.md).
It supplements the strict CFG inspector without authorizing AOT roots.

Tested NDK package: `27.1.12297006`. Set `ANDROID_NDK_HOME` to that installed NDK,
and place Ninja on PATH, or supply `--ninja` with an installed SDK Ninja executable.

```sh
python tools/android_smoke.py --ndk "$ANDROID_NDK_HOME"
python tools/android_smoke.py --ndk "$ANDROID_NDK_HOME" --entry-dir local/entry-probe
```

PowerShell uses `$env:ANDROID_NDK_HOME` instead. For example, with the tested SDK:

```powershell
python tools/android_smoke.py --ndk "$env:ANDROID_HOME/ndk/27.1.12297006" --ninja "$env:ANDROID_HOME/cmake/3.22.1/bin/ninja.exe" --entry-dir local/entry-probe
```

The smoke build uses `arm64-v8a`, API 26, and disables host-executed tests during
cross-compilation. It compiles native components only. The separate
[synthetic Android host probe](android-host.md) builds an SDL/Vulkan diagnostic
APK without game inputs. Guest rendering, product Gradle integration and real-device
execution remain separate work.

## Repository audit

Stage only explicitly reviewed source/configuration/docs, then run:

```sh
git diff --cached --check
python tools/repository_check.py
git diff --cached --stat
```

The audit checks the index for forbidden paths, binary signatures, large files,
credential patterns, documentation links and required ignore coverage. It complements
manual review; it cannot prove arbitrary renamed content is redistributable.

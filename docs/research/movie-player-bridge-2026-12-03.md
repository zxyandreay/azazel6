# Shared movie-player current-PTS continuation

**Later continuation:** the checked virtual-timer handler passed this
document's next strict stop and produced a 3D character scene. See
[post-movie virtual-timer evidence](post-movie-vtimer-2026-12-10.md).

**VERIFIED Windows execution, updated 2026-12-10:** the exact-ISO hybrid moved past
`scePsmfPlayerGetCurrentPts` (`0x3ED62233`) using the existing pinned
PortableKit `Player` table. One Tekken 6 entry function still executed as
native AOT, with interpreter fallback for uncovered code. The game remains
short of title boot, menus and gameplay.

## Runtime seam

The profile's [ADR-0006](../decisions/ADR-0006-profile-movie-player-bridge.md)
describes the build-time bridge. It compiles the unmodified pinned
`host/hle/hle_psmfplayer.cpp` once inside a profile translation unit, then
binds the missing NID to that file's authoritative player state. The external
checkout remains clean at `33800c4060c53f3233e08f8ab2cc4590a0872063`.
No shadow clock or second decoder was added. Invalid player/status, no picture,
bad guest output and unrepresentable PTS return explicit errors without an
output write. The binding is absent when the AVC decoder is unavailable.

## Exact-input evidence

The exact ISO SHA-256 was
`45e9eaa105afda7c44204909e7fa22321236c89158bd7d26b52aba2f2e0794c8`.
All runs used `--require-aot --trace-mpeg` and a bounded `render-game` run:

| Windows bound | Native AOT entry calls | Interpreted instructions | Observed result |
| --- | ---: | ---: | --- |
| 250,000 dispatches | 1 | 169,552,155 | Current-PTS calls succeeded through video PTS 963,963; dispatch limit reached |
| 1,000,000 dispatches | 1 | 620,729,112 | 6,158 current-PTS calls succeeded through PTS 9,252,243; dispatch limit reached |
| 2,000,000 dispatches | 1 | 986,736,297 | 10,573 current-PTS calls, then movie Stop/Delete and a strict missing `ThreadManForUser::0x542AD630` import |

The longer run modeled 113,695 ms and 6,815 VBLANKs. Its 960x544 Vulkan
capture was uniformly black. It did not reach movie completion or a new
strict import stop. Traces and captures remain ignored under
`local/portablekit-psmf-bridge-2026-12-03/` and
`local/portablekit-psmf-1m-2026-12-03/`. The 1,000,000-dispatch option has a
120-second host execution deadline. These bounded observations prove the
PTS binding continued actual game execution; they do not prove every possible
movie-player lifecycle or an on-screen movie frame.

**VERIFIED input inspection, 2026-12-10:** after exact ISO validation, the
opening PSMF header's start and end timestamps were 90,000 and 15,957,852
ticks, a duration of about 176.3 seconds at 90,000 ticks/second. The
1,000,000-dispatch run reached a picture PTS about 103 seconds after that
start, so it cannot establish the movie's end.

**VERIFIED longer run, 2026-12-10:** the movie player reported PTS up to
15,864,849, then logged successful Stop and Delete calls near the PSMF
header's end timestamp. The runtime stopped at the next unimplemented import,
`ThreadManForUser::0x542AD630`, at PC `0x08B88EF8`; it did not exhaust the
2,000,000-dispatch budget. Virtual time reached 187,667 ms and 11,249
VBLANKs. The 960x544 Vulkan capture had 649 nonblack pixels forming a small
lower-right loading indicator; no title screen or menu was visible. Evidence
is ignored under `local/portablekit-psmf-2m-escalated-2026-12-10/`.
**DOCUMENTED:** [PSPSDK identifies this NID as
`sceKernelSetVTimerTime`](https://pspdev.github.io/pspsdk/pspthreadman_8h_source.html),
an in/out virtual-timer clock operation. The pinned runtime has virtual-timer
state but no binding for this NID; no return value has been guessed.

**VERIFIED Windows loader fix, 2026-12-10:** the rebuilt probe initially did
not print its media-validation marker and timed out before guest execution.
A visible Windows dialog identified missing `avcodec-61.dll`: the pinned
FFmpeg DLLs were in `bin/`, while the executable was in `bin/Release/`.
The profile build now copies `avcodec-61.dll`, `avutil-59.dll` and
`swresample-5.dll` beside the executable. The copies matched source hashes,
and a direct launch passed the synthetic GE check without a `PATH` override.
The first attempt under `local/portablekit-psmf-2m-2026-12-10/` provides no
game-execution evidence. The successful longer run used the same pinned DLLs
via the normal runtime path before this packaging fix.

**VERIFIED Android build, packaging and translated-emulator execution:** the same bridge compiled into the
ARM64 hybrid APK. The signed package SHA-256 is
`b983e558ab65ac2014c91ff345cc7af8f0b9bb0564f2b3f448dafb2523c0fb79`.
Its report passed AArch64, 16 KiB ELF/ZIP alignment, Android 29 imports and
signature checks. The APK contains no game files. It installed and launched
on the local x86_64 emulator with ARM64 translation. The exact ISO and
prepared ELF in app-private storage matched their expected hashes. A settled
run logged `native_aot_entry_calls=1`, interpreter per-PC counts above one
million, 268 imports, zero logging stubs and a strict 100,000-dispatch stop
after 728 VBLANKs. A second run also logged one native AOT entry and stopped
at the same bound after 475 VBLANKs. Its focused 2400x1080 screen capture
was black after dismissing Android's immersive-mode tutorial; it did not
verify new game pixels. The first cold-boot attempt was interrupted by an
emulator activity restart before exact-input validation finished, with no
native crash. Logs and captures remain ignored under
`local/android-game/psmf-bridge-2026-12-03/`. **Android current-PTS execution,
movie completion and title rendering remain unverified.** The APK's
`build-report.json` intentionally records only build/package checks.

Next: implement the checked `sceKernelSetVTimerTime` contract
contract, then continue bounded post-movie startup and repeat on Android.
ATRAC ID-pool and GE
completion semantics remain open. Physical ARM64 behavior is untested.

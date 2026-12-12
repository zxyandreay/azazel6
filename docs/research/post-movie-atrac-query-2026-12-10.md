# Post-movie ATRAC second-buffer continuation

**VERIFIED Windows exact-ISO hybrid execution, 2026-12-10.** The pinned ATRAC
decoder's loaded ID table answered `sceAtracIsSecondBufferNeeded`
(`sceAtrac3plus::0xECA32A99`) through the
[profile bridge decision](../decisions/ADR-0007-profile-atrac-second-buffer-bridge.md).
The observed game call used loaded ID 0, for which the pinned decoder model
requires no second buffer. Absent, unloaded and out-of-pool IDs return the
decoder's existing errors; synthetic tests cover those boundaries. The
external PortableKit checkout stayed clean and pinned. [PSP library records
identify the NID](https://pspdev.github.io/psplibdoc/modules/libatrac3plus.prx_sceAtrac3plus.html).

The exact ISO SHA-256 was
`45e9eaa105afda7c44204909e7fa22321236c89158bd7d26b52aba2f2e0794c8`.
A bounded `--require-aot --dispatches 2000000` Windows run recorded one native
Tekken entry call and 1,351,376,128 interpreted instructions. It stopped at
its dispatch limit, not at an HLE import. Virtual time reached 194,558 ms
and 11,662 VBLANKs. The 960x544 Vulkan capture had 522,240 nonblack pixels
and visibly showed a different rendered character and stage with large
`GAME OVER` lettering. This and the preceding 3D capture show scene
progression. They do not prove interactive fighting, correct animation,
audio output, title/menu navigation or physical-device rendering. The log
and capture remain ignored under `local/portablekit-atrac-query-2m-2026-12-10/`.

**VERIFIED Android build and packaging:** the same bridge compiled and linked
into ARM64 `libmain.so`. A local signed debug APK with SHA-256
`cdbaabd9764e6119936f5badfc822bc886781cc89db54fe271a70c307938da00`
passed AArch64, 16 KiB ELF/ZIP alignment, Android 29 imports and signature
checks. It uses the prior ignored debug key for emulator upgrades and includes
no game files. This package has not been installed or launched. Its
`build-report.json` records build checks only. The previous virtual-timer APK
executed one native AOT call with interpreter fallback on an ARM64-translating
x86_64 emulator to its earlier 100,000-dispatch bound; that does not verify
this later ATRAC path on Android.

**Later continuation:** a 3,000,000-dispatch run reached `sceKernelStopVTimer`;
the checked profile handler passed it twice and captured another 3D scene.
See [timer-stop evidence](post-game-over-vtimer-stop-2026-12-12.md).
Android still needs a longer bounded run to reach this post-movie state.
Physical ARM64, controls, audio output and playable combat remain unverified.

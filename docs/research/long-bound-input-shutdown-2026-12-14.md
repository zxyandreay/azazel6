# Longer hybrid run, Android guest input and finite boot bound

**VERIFIED Windows host lifecycle, 2026-12-14.** Two exact-ISO,
6,000,000-dispatch runs reached their bound and printed the native AOT,
interpreter and capture results, then exited with Windows access violation
`0xC0000005`. The second run printed markers after both the HLE histogram and
kernel thread summary, localizing the failure after diagnostics. The profile
had omitted `adhoc_shutdown()` even though pinned PortableKit's own game
entry point calls it after `runtime.run()` and on exceptions. Matching that
shutdown order in the profile produced a clean bounded return code `3` on the
same input and bound. This is an observed lifecycle fix for the Windows probe;
the exact allocation or thread that caused the earlier exit fault was not
isolated. The runner now reports an access-violation exit as
`host_access_violation` even when AOT counters were printed.

The clean Windows run validated ISO SHA-256
`45e9eaa105afda7c44204909e7fa22321236c89158bd7d26b52aba2f2e0794c8`,
recorded one native Tekken entry call, 108 native hot-function calls and
4,303,411,260 interpreted instructions, and reached 514,054 ms virtual time.
It stopped at the configured dispatch limit without a missing strict HLE
import. Its 960×544 final Vulkan capture was black (zero nonblack pixels);
this does not establish a title screen. Logs, capture and JSON remain ignored
under `local/portablekit-hot-aot-6m-shutdown-2026-12-14/`.

**VERIFIED Android guest input on an ARM64-translating x86_64 AVD.** A signed
two-function ARM64 APK (SHA-256
`8a04a33cd59b6cb15df7acd9692d1d441e70681ccaed6e701c3e2872ccb2d63a`)
installed over the previous build with the same private debug key and retained
the exact ISO and ELF in app-private storage. An Android-only pass-through
around the shared `sceCtrlReadBufferPositive` HLE logged the button word it
wrote to checked guest memory. The emulator's virtual controller had analog
axes and held Cross; the game log recorded `[game_pad] buttons=0x00004000`,
`native_aot_entry_calls=1`, `native_hot_aot_calls=1`, then its former
100,000-dispatch guard. This proves a game HLE read received the button word
on the translated AVD. It does not prove title navigation, combat input or
physical-controller behavior. The virtual device was created using Android's
documented [uinput command format](https://android.googlesource.com/platform/frameworks/base.git/+/c7669e8cb18778561e35cb4df01c1f84b0dab4f4/cmds/uinput/README.md).
The private log remains ignored under
`local/android-game/hot-aot-2026-12-12/game-pad-runtime-emulator.log`.

**VERIFIED finite longer Android boot.** The profile now explicitly sets a
4,000,000,000-dispatch guest limit instead of its first-device 100,000 guard.
The signed long-bound APK (SHA-256
`95a75e28d3a5de3e87e50cb1e5905d22546f97bc7a4e5386d3879a1e84ef1283`)
passed package checks, installed as an upgrade and revalidated the exact ISO,
prepared ELF and AOT source. On the same 3 GiB API 37 translated AVD it
recorded one native call to each reviewed function and guest-time progress
at 15,718, 30,746, 45,751, 60,755 and 75,880 ms. The old APK stopped near
12 seconds virtual time, so this demonstrates actual execution past that
artificial guard. The app was intentionally force-stopped after the smoke;
the 4-billion-dispatch bound itself was not exhausted. No missing strict HLE
import appeared in the observed interval.

One focused device capture after the 30-second marker was 2400×1080 and had
zero nonblack pixels. Vulkan initialization and guest progress therefore do
not establish later Android game rendering. The private log, capture and APK
remain ignored under `local/android-game/long-bound-2026-12-14/`. The
`build-report.json` records package checks only; device observations are in
the separate log and capture. Physical ARM64, title/menu rendering, interactive
combat and audible game output remain unverified.

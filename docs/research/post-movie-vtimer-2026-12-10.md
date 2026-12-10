# Post-movie virtual-timer continuation

**Later continuation:** the profile ATRAC second-buffer bridge passed this
document's strict audio stop and captured a later `GAME OVER` scene. See
[ATRAC continuation](post-movie-atrac-query-2026-12-10.md).

**VERIFIED Windows exact-ISO hybrid execution, 2026-12-10.** The profile's
checked `sceKernelSetVTimerTime` (`ThreadManForUser::0x542AD630`) handler passed
the previous strict stop. It uses the pinned PortableKit `VTimer` object and
virtual clock, reads the requested 64-bit guest time, writes the previous time
back to the same checked guest address, and keeps running timers advancing.
Unknown UIDs, invalid or unaligned guest addresses and clock overflow fail
without a state or guest-memory write. The handler returned success for the
game's observed timer UID 262 and requested time zero. Synthetic tests cover
the success and failure cases. [PSPSDK documents the in/out clock
contract](https://pspdev.github.io/pspsdk/pspthreadman_8h_source.html).

The bounded run used the exact USA ISO with SHA-256
`45e9eaa105afda7c44204909e7fa22321236c89158bd7d26b52aba2f2e0794c8`,
`--require-aot`, a 2,000,000-dispatch cap and a 240-second host deadline. It
recorded one native Tekken entry call and 1,348,197,924 interpreted
instructions. After movie teardown, the 960x544 Vulkan capture showed a
rendered character standing in a 3D scene with large in-game lettering;
522,240 pixels were nonblack. This establishes actual game graphics beyond
the opening logo. It does not establish a title screen, menus, player input,
combat simulation or audio output. The run stopped strictly at missing
`sceAtrac3plus::0xECA32A99` from the game's ATRAC sound thread at PC
`0x08B89030`, virtual time 193,240 ms and 11,583 VBLANKs. The ignored log and
capture are under `local/portablekit-vtimer-2m-2026-12-10/`.

**DOCUMENTED audio NID:** [PSP library records identify `0xECA32A99` as
`sceAtracIsSecondBufferNeeded`](https://pspdev.github.io/psplibdoc/modules/libatrac3plus.prx_sceAtrac3plus.html).
Pinned PortableKit already models loaded ATRAC IDs and its second-buffer
contract, but this NID is not bound. No return value has been invented.

**VERIFIED Android build, package and translated-emulator execution:** the
same timer handler compiled into ARM64 `libmain.so`. A signed local debug APK
with SHA-256
`3c3cd7a46dd5071b215c36ccfe865079f396db0a6b0c1e92248a4e6c0f2f85ad`
passed AArch64, 16 KiB ELF/ZIP alignment, Android 29 imports and signature
checks. It was signed with the previous private debug key, upgraded the app on
an API 37 x86_64 emulator advertising ARM64 translation, and retained the
user-supplied exact ISO and ELF in app-private storage. The runtime log again
matched the exact ISO and prepared ELF hashes, recorded
`native_aot_entry_calls=1`, interpreter per-PC instruction counts, 541
implemented imports and zero logging stubs, then stopped at Android's
100,000-dispatch guard after 1,039 VBLANKs. The private log is ignored under
`local/android-game/vtimer-upgrade-2026-12-10/`. This Android run did not
reach movie PTS, the timer handler, the ATRAC boundary or the 3D scene;
physical ARM64 execution remains untested. The APK's `build-report.json`
intentionally reports build checks only, not device observations.

Next: bind the ATRAC query to the existing decoder state with strict invalid-ID
behavior, rerun the bounded hybrid, then extend the Android bound to reach
the same later guest state. Physical ARM64 gameplay remains untested.

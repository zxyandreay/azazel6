# Post-game-over virtual-timer stop

**VERIFIED Windows exact-ISO hybrid execution, 2026-12-12.** A
3,000,000-dispatch diagnostic on the previous ATRAC build reached a strict
`ThreadManForUser::0xD0AEEE87` stop after 1,403,136,611 interpreted
instructions. [PSP library records identify this NID as
`sceKernelStopVTimer`](https://pspdev.github.io/psplibdoc/modules/threadman.prx_ThreadManForUser.html).
The pinned PortableKit kernel already owns the timer object and virtual clock.
The Tekken profile now stops that same object, accumulates elapsed virtual
microseconds, and returns 1 for a running timer, 0 for an already stopped
timer, and the pinned unknown-VTimer error for an absent UID. Clock regression
or overflow refuses mutation. [PSPSDK documents the timer API](https://pspdev.github.io/pspsdk/group__ThreadMan.html);
the previous-state return behavior is also documented in the
[Jpcsp implementation](https://www.javatips.net/api/jpcsp-master/src/jpcsp/HLE/modules/ThreadManForUser.java).
Synthetic tests cover all transitions and failure boundaries.

The revised exact-ISO Windows run validated SHA-256
`45e9eaa105afda7c44204909e7fa22321236c89158bd7d26b52aba2f2e0794c8`.
It observed two successful stops on timer UID 262, first at 8,204,378 elapsed
microseconds and later at 56,000, with a checked reset between them. It
recorded one native Tekken AOT entry call and 2,224,734,178 interpreted
instructions, then stopped at its 3,000,000-dispatch bound, rather than a
missing HLE import. Virtual time reached 225,588 ms and 13,522 VBLANKs.
Its 960x544 Vulkan capture had 522,215 nonblack pixels and visibly showed
two rendered fighters in a different stage under `GAME OVER` lettering.
The captures and logs remain ignored under
`local/portablekit-atrac-query-3m-2026-12-10/` and
`local/portablekit-stop-vtimer-3m-2026-12-12/`.

**VERIFIED Android ARM64 build, signed package and translated-emulator startup.**
The StopVTimer handler compiled into the shared ARM64 `libmain.so`. A local
debug APK, SHA-256
`ccb5514bd9b02d8e733b6f5e05834013e8e1f3b8f24a1bc7be53c96d64aff42c`,
passed AArch64, 16 KiB ELF/ZIP alignment, Android 29 symbol-import and v3
signature checks. It carries no ISO or generated game source. An API 37
x86_64 AVD advertising `arm64-v8a` translation installed the APK. The first
launch on its default 2 GiB RAM setting was killed by Android's low-memory
killer before game counters appeared. A retry with 3 GiB guest RAM kept the
app alive. Its private log revalidated the exact ISO and prepared ELF,
recorded `native_aot_entry_calls=1`, logged interpreter per-address counts,
and stopped at the Android 100,000-dispatch guard after 1,022 VBLANKs. The
log is ignored at
`local/android-game/stop-vtimer-2026-12-12/game-runtime-emulator.log`.
This Android run did not reach the timer stop or later 3D scene; the package's
`build-report.json` records build checks only.

**Unverified:** title and menu navigation, interactive combat and controls,
audio output, Android post-movie rendering and physical ARM64 execution.
The next bounded Windows run reached `sceKernelGetVTimerTime`; a checked
handler for that read and a second native Tekken function are documented in
[the continuation](hot-aot-vtimer-read-2026-12-12.md). Further execution
should remain bounded and address observed boundaries only.

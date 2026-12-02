# Android CancelWakeup continuation and app branding

**VERIFIED, 2026-12-02:** the exact-ISO hybrid Android APK moved past its
previous `sceKernelCancelWakeupThread` stop. This was a context-policy error in
the Azazel6 PortableKit profile, not a missing game function. The one-function
Tekken AOT corpus, shared interpreter, ISO, FFmpeg, Vulkan and strict HLE
runtime remain the same. Generated code and game files remain in ignored
`local/` paths.

## Source and change

The old profile handler rejected the call whenever guest interrupts were
disabled. In [PPSSPP revision `a98c64d5`](https://github.com/hrydgard/ppsspp/blob/a98c64d5f0619c2bad80b1423ab467bb18d4c4eb/Core/HLE/sceKernel.cpp),
the NID `0xFCCFAD26` has no interrupt-context restriction. Its
[thread implementation](https://github.com/hrydgard/ppsspp/blob/a98c64d5f0619c2bad80b1423ab467bb18d4c4eb/Core/HLE/sceKernelThread.cpp)
resolves zero to the current thread, returns the pending wakeup count, and
clears that count. This is source evidence for the scoped context change,
not hardware verification of every thread state.

The profile now uses its existing tested UID lookup and count-clearing helper
in disabled-interrupt contexts as well. Unknown and dormant target errors
remain explicit; no import is made to return unconditional success. The
primary AOT lane's separately modeled HLE contract was not changed. Four
bounded log lines report caller/target UID, interrupt state and result.

## Exact-input Android run

The local API 37 x86_64 AVD advertised ARM64 translation through
`libndk_translation.so`. The signed `arm64-v8a` APK installed, launched and
had SHA-256
`7522d3eb68ae55cf58e7b7eb0036729b12c007b499063584f18d4f3077c04bcd`.
It
rechecked ISO SHA-256
`45e9eaa105afda7c44204909e7fa22321236c89158bd7d26b52aba2f2e0794c8`
and prepared ELF SHA-256
`60eb876806e8625161c24e65aab6d906fc9d5740777fbcfafe7ef0fa9920c01d`.
It logged `native_aot_entry_calls=1` and strict HLE with 268 imports and zero
logging stubs. The first observed CancelWakeup call returned `0x11` (17 queued
wakeups) for the current thread. A later call for that thread ran with
interrupts **off** and returned zero. The next two observed calls returned
zero with interrupts on. The guest continued to the 100,000-dispatch bound
at `0x08987E80` with 988 VBLANKs, rather than the prior CancelWakeup stop.
The interpreter's per-PC histogram in the local log includes addresses with
more than 900,000 interpreted instructions. The log is retained only at
`local/android-game/game-2026-12-02.log`.

**VERIFIED Windows continuation:** after rebuilding the same profile, a
250,000-dispatch exact-ISO run measured one native AOT entry call and
117,411,193 interpreted instructions. It stopped at the next strict import,
`scePsmfPlayerGetCurrentPts` (`0x3ED62233`, PC `0x08B89258`), rather than
returning a fabricated timestamp. Its captured 960x544 frame was black.
The result and capture remain in ignored `local/portablekit-hybrid-2026-12-02/`.

**NEXT RUNTIME SEAM:** pinned PortableKit keeps its movie `Player` table,
`picture_pts` and clock state private inside `host/hle/hle_psmfplayer.cpp`;
the profile cannot read the authoritative player without duplicating state.
The [pinned PPSSPP PTS reference](https://github.com/hrydgard/ppsspp/blob/a98c64d5f0619c2bad80b1423ab467bb18d4c4eb/Core/HLE/scePsmf.cpp)
checks player/status and first-frame availability before writing a PTS value.
A correct PortableKit implementation needs a generic movie-player API or
handler in the external pinned runtime, with checked output memory and
status/error tests. Binding an unconditional success or deriving a new clock
in this game profile would hide the missing behavior.

**LIMITS:** this run did not establish a title screen, menus, combat or game
audio. The emulator's System UI ANR obscured the game surface; its capture
verified the new original crimson splash mark, not a game frame. The earlier
hybrid APK's Bandai Namco Games logo capture remains separate rendering
evidence. A physical ARM64 device, graphical ISO picker, movie-player current
PTS, ATRAC pool semantics and GE completion remain open. The final icon-only
package refresh has SHA-256
`400c19370554e8f8deb4c7c76ed2c504d2d39c662c4e0e690ed65e22a2176992`.
Its signature, native imports, 16 KiB alignment and ZIP integrity passed; it
requires its own install/render check if presented as device-tested.

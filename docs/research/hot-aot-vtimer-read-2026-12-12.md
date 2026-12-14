# Shared VTimer read and second native Tekken function

**VERIFIED Windows exact-ISO continuation, 2026-12-12.** A bounded
4,000,000-dispatch run reached strict `ThreadManForUser::0x034A921F` after
2,130,411,211 interpreted instructions, with a rendered 3D `GAME OVER` scene.
[PSP library records identify the NID as
`sceKernelGetVTimerTime`](https://pspdev.github.io/psplibdoc/modules/threadman.prx_ThreadManForUser.html).
The profile now reads the pinned `VTimer` and its virtual clock, validates an
aligned mapped eight-byte guest output, and writes the current 64-bit time.
Unknown timer IDs, bad output addresses, clock regression and overflow fail
without changing timer state or output. Synthetic tests cover these cases.
The earlier StopVTimer and SetVTimerTime handlers retain the same owner.

With only the previously reviewed AOT entry linked, the revised exact-ISO
Windows run observed repeated timer reads, reached the 4,000,000-dispatch
limit, recorded one native entry call and 2,835,878,066 interpreted
instructions, and reached 346,673 ms of virtual time. Its final Vulkan
capture was black during a later transition; it does not show a title or menu.

**VERIFIED second native function on Windows.** The hot interpreter histogram
pointed to the loop around `0x08AA2B74`. Exact-EBOOT inspection found its
complete 224-byte, 56-word function at `0x08AA2AE0`, from stack prologue
through return, with one known direct call and no unresolved transfer or
BREAK site. The input ELF SHA-256 remained
`e0ed418952c51032796ebc54584592a9f6075495229f6d12d5065f3186bcb55f`.
The pinned compiler generated only the 276-byte entry and this function,
with 56 and 50 registered control PCs, respectively. The 172,992-byte local
C++ source has only the compiler's two invalid-internal-entry guards and no
unsupported instruction site. Generation source, report and the game's ISO
stay ignored under `local/`.

The exact-ISO 4,000,000-dispatch Windows hybrid with both functions linked
recorded **one native Tekken entry call, 72 native hot-function calls and
2,691,037,391 interpreted instructions**. It reached its dispatch limit
without a new strict HLE stop. The final black capture had the same SHA-256
`72b5bc6754b5bdaa59f93770c20d14ee905d2bfdc4fd2233cb24ddf078e2dfce`
as the one-function VTimer-read baseline. The runs reached different virtual
times and stop PCs at the same dispatch cap; these observations prove native
execution and continued interpreter fallback, not a measured speedup or
full semantic equivalence. Logs and captures remain in
`local/portablekit-vtimer-read-4m-2026-12-12/` and
`local/portablekit-hot-aot-4m-2026-12-12/`.

**VERIFIED Android package and translated-AVD execution.** The two-function
ARM64 `libmain.so` linked into a signed, installable debug APK (SHA-256
`c82697e0916adfe58ca911ea5fa3015ffdb35c626237e7a107d4562e0ab2b975`).
The package checks passed AArch64 and 16 KiB ELF/ZIP alignment, Android 29
imports and signature verification. On a 3 GiB API 37 x86_64 AVD with ARM64
translation, the APK installed and launched using the exact game inputs in
app-private storage. Its log revalidated the ISO, prepared ELF and AOT-source
hashes above, then recorded `native_aot_entry_calls=1` and
`native_hot_aot_calls=1`. It also logged interpreter execution at uncovered
PCs, 708 VBLANKs and a stop at the configured 100,000-dispatch limit. The
private log copy is ignored under
`local/android-game/hot-aot-2026-12-12/game-runtime-emulator.log`. The app
initialized Vulkan and audio, but this run does not verify a new Android game
frame or audible game output. The hot-function call on this translated AVD is
native code in the ARM64 APK; it does not establish physical ARM64 performance.

**Open:** title, menus, interactive combat, controls, audio output, later
Android rendering and physical ARM64 behavior.

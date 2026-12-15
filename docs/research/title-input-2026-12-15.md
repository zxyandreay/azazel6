# Title prompt and guest controller input

**VERIFIED on Windows, 2026-12-15.** Exact-ISO, strict-HLE hybrid Vulkan runs
used pinned PortableKit's virtual gamepad and a pass-through observation of
the shared `sceCtrlReadBufferPositive` handler. The observer calls the original
handler once, reads only a checked 8-byte guest sample, and changes no PSP
controller state. The exact ISO SHA-256 was
`45e9eaa105afda7c44204909e7fa22321236c89158bd7d26b52aba2f2e0794c8`.

In the clean 1,000,000-dispatch Start run, a four-frame Start tap at presented
frame 600 appeared in the guest input buffer as `0x00000008`, then returned to
zero. Captures at frames 720, 840, 960 and 1,080 showed the game's
`PRESS START BUTTON` prompt and NAMCO copyright on a mostly black target.
Later captures showed versus and `GAME OVER` fight imagery. The run returned
the expected research-boundary code with one native entry call, 68 native
hot-function calls and 792,708,951 interpreted instructions. The private
report, log and frames are under `local/portablekit-guest-pad-start-2026-12-15/`.

In a separate two-button trace, Start at frame 600 and Cross at frame 900 were
both observed in checked guest memory. The caller was `user_main` (UID 258) at
guest PC `0x08B89088`; the words were `0x00000008` and `0x00004000`
respectively. This proves the game main thread sampled both buttons. That run
later exited with intermittent Windows access violation `0xC0000005` after
printing its bounded-stop diagnostics; its runner correctly classified the
overall run as `host_access_violation`. The guest input observations remain
useful but are not evidence of a clean run or menu navigation.

A separate live-input run sent a first four-frame Start tap, observed the title
prompt, then sent a second tap while it remained visible. The second tap also
reached the renderer pad; subsequent captured output moved through a black
transition to a Lei versus Xiaoyu loading screen. A 120-frame Start hold in
another run led to a Raven versus Wang loading screen. Neither run captured a
main menu or character-select screen. The short-tap live run completed cleanly
at its 2,000,000-dispatch bound with one native entry call, 102 hot calls and
1,460,986,153 interpreted instructions. Logs and frames remain ignored under
`local/portablekit-live-menu-2026-12-15/`. The first live-input line written
by PowerShell had CRLF and was rejected as an unknown button; subsequent
LF-only lines worked. Future live input should append LF-only bytes.

**DOCUMENTED by the user:** their PSP play experience has a `GAME OVER`
overlay during idle launch until a button is pressed. These captures and guest
input checks support an input-responsive launch sequence, but do not establish
that the observed fight imagery is live playable combat. The earlier
[frame timeline](frame-timeline-2026-12-14.md) and a private movie trace also
showed `opening.pmf` finishing and then being opened a second time. The trace
run ended with the same intermittent post-diagnostic host access violation, so
its overall status is unverified. The menu path, game modes, character select,
actual fight controls and Android title/input progression remain open.

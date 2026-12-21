# Milestone 004: graphics and input

**VERIFIED, 2026-12-21 Android menu rendering.** The actual game rendered its
profile flow, main menu, Arcade character roster and a live Stage 1 match on
a translated x86_64 AVD running the signed ARM64 hybrid APK. Start, Cross,
D-pad Right and Square were observed at the game's PSP controller read.
Start opened Pause; Cross resumed gameplay; Panda's measured health fill
declined during Square input. Full-match completion, repeatable combat controls,
physical ARM64 GPU behavior and audio output remain open. See
[Android Arcade evidence](../research/android-menu-arcade-2026-12-21.md).

**VERIFIED, 2026-12-21 later Android navigation.** Panda took the first
Arcade round, the game began round two, and the Pause Screen returned to the
main menu. Story Battle's intro, character roster and Lars narrative panel
rendered on Android; the later frame gap and resumed frame count are documented in the
[Story boundary](../research/android-story-navigation-2026-12-21.md).

**VERIFIED, 2026-12-15 Windows controlled fight rendering.** The exact-ISO
hybrid showed actual main-menu and character-select transitions followed by
Alisa versus Panda in Arcade Battle Stage 1. The match timer and health
changed, and Start opened the fight pause screen. Square reached the guest
input buffer, but its causal combat effect is unverified. The later Android
device run above now verifies game menus and fight rendering. See
[Arcade Battle evidence](../research/arcade-battle-windows-2026-12-15.md).

**VERIFIED 2026-12-02 Android shell and startup:** the hybrid APK's original
crimson launcher/splash rendered on the translated AVD. Its guest passed the
previous CancelWakeup guard and reached a bounded dispatch limit; this run
did not capture a game frame. The earlier opening-logo evidence remains valid,
and title, combat and physical ARM64 rendering remain open. See
[continuation evidence](../research/cancel-wakeup-android-2026-12-02.md).

**VERIFIED 2026-11-22 hybrid lane:** an earlier signed ARM64 hybrid Android
APK rendered the actual Bandai Namco Games opening logo on an x86_64 AVD with
ARM64 translation. The final font-bearing APK executed AOT and interpreter
fallback but stopped under strict HLE before a verified game capture. The
separate primary AOT lane's scanout remains black. No title/menu or physical
ARM64 rendering is established. See [Android evidence](../research/hybrid-android-apk-2026-11-22.md).

**2026-11-05 local continuation:** validated ISO access allows the media worker to
complete and startup to advance to a new guarded callback. Scanout remains black;
neither visual gate is complete. See [media evidence](../research/local-media-continuation.md).

**IN PROGRESS, reviewed 2026-11-01.** The bounded native startup completes registration and
enable of its VBLANK handler. The [display foundation](../research/display-foundation.md)
adds synthetic clock, interrupt delivery, wait/cancellation and framebuffer contracts.
No visual gate is complete. At the initial handoff, startup reached registration of
its VBLANK handler after owning a GE finish callback. The EDRAM size query is
implemented against allocated guest VRAM. All 59 constructors, the 2048-record
initialization loop and the documented startup kernel services complete; two
worker threads now wait on their shared event flag. See [handoff evidence](../research/ge-callbacks.md).

This is a dependency handoff, not completion of Milestone 003. Its title-screen
gate remains open: display events and graphics integration are now required to
continue toward it. Filesystem, module-loading and additional kernel contracts
remain Milestone 003 work when observed. This earlier handoff did not have a
playable result; the later controlled Windows match is recorded above.

A separate optional PortableKit Windows Vulkan contract verifies synthetic colored
stripes and 139,264 pixel/padding words by GPU readback. It does not execute the
game or satisfy the Android visual gate. Its depth-address handling remains an
integration gap; see [reuse evidence](../research/portablekit.md).

## Ordered implementation tasks

1. Implement checked VBLANK subinterrupt registration, enable/disable/release and
   ownership. Begin with observed interrupt 30/subinterrupt 0; validate the handler
   `0x08AC6C74` and its required AOT coverage before allowing execution.
2. Establish a separate guest display clock and deterministic event ordering.
   Preserve documented LCD timing; host profiling time is not guest simulation
   time. Integrate interrupt suspension, full CPU context preservation, callback
   return, waiting threads and cancellation. Test synthetic time explicitly;
   never call synthetic ticks real game timing or return successful waits early.
3. Model framebuffer descriptors and latch behavior, with bounded guest RAM/VRAM
   ranges. Implement only observed display services and verify their error and
   synchronization contracts against pinned references.
4. Implement bounded GE list ownership, stalls and completion, then SIGNAL/FINISH
   dispatch to owned callbacks. Test pointer arithmetic, command budgets, invalid
   control flow, deletion/reuse and callback ordering before connecting rendering.
   Unsupported commands remain explicit failures.
5. Add the native Android surface and Vulkan backend for the observed command
   subset. Keep Yakumo external and unchanged; reusable renderer extraction needs
   a reviewed dependency/ownership decision and independent contract tests.
6. Connect gamepad/touch input and verify menus on Android. Keep stock 480x272
   semantics while validating graphics. Ultrawide, texture replacements and combat
   modifications remain later milestones.

## Implementation checkpoint

- **VERIFIED native (2026-11-01):** optional checked scanout capture now bridges
  the real entry probe to local RGBA/PPM evidence. At the 51-frame/50-completed-list
  checkpoint, the current 480x272 scanout is uniformly black (zero nonblack
  pixels). This does not satisfy the visible-menu gate. The main callback polls
  the waiting media worker, preserving its startup state until completion; the
  workspace has only EBOOT and no readable disc/assets. See
  [dependency and capture evidence](../research/umd-wait-continuation.md#main-thread-dependency-and-actual-scanout-2026-11-01).

- **VERIFIED synthetic (2026-10-29):** CPU readback converts the current
  480x272 framebuffer to tightly packed RGBA bytes for 5650, 5551, 4444 and
  8888 formats. It validates canonical RAM/VRAM ranges, omits stride padding,
  respects pending base latches and returns no pixels when display is off.
  A synthetic GE command list now passes through clear execution, framebuffer
  latch and pixel readback. This diagnostic API does not present a scene or
  advance guest time; Vulkan presentation and game drawing remain open.

- **VERIFIED synthetic (2026-10-29):** simultaneous display and timeout waits
  become ready together before priority selection. The framebuffer latch is
  published before thread selection, and existing VBLANK handler restoration
  contracts pass. Subframe timeout events are bounded independently of LCD
  frames; copied CPU contexts cannot enter timed waits. This advances the shared
  Milestone 003/004 scheduler foundation, not game drawing or title boot.

- **VERIFIED:** observed VBLANK registration/enable, handler AOT coverage and
  synthetic full-context delivery on an owned stack.
- **VERIFIED:** exact rational LCD event clock, VBLANK phases, waiting/cancellation
  and integrated event ordering in synthetic execution. An explicit bounded idle producer executes the real handler once all threads
  block. Runnable guest-time accounting remains required; dispatch counts are not
  elapsed guest cycles.
- **VERIFIED:** checked framebuffer descriptors/latches and the observed display-off
  SetFrameBuf/WaitVblank path. Other display services remain observation-driven.
- **VERIFIED (2026-10-25):** the real frame-flip path latches framebuffer
  `0x04044000` after WaitVblankStartCB waits for a new edge. Only inactive PSP
  callbacks are supported; callback notification/delivery remain unimplemented.
  Dynamic GE enqueue now checks live writeback ownership and FINISH delivery.
  Two clear-mode sprite PRIMs now write guest VRAM; FINISH clock queries and
  guarded interrupt returns complete. General scene drawing and presentation remain open.
- **VERIFIED:** [GE control-stream contracts](../research/ge-lists.md), including
  stalls, control-flow budgets, stale callback generations and actual synthetic
  AOT callback returns. The first real initialization list completes EnQueue/ListSync with retained
  state. Written live-partition submissions and synthetic FINISH delivery are checked;
  only the bounded RGB565 clear subset executes; general drawing and asynchronous
  guest producers remain rejecting.
- **VERIFIED:** a separate [Android host probe](../development/android-host.md)
  compiles SDL/Vulkan surface ownership, a synthetic clear presenter and a sampled
  input adapter into signed ARM64 and x86_64 APKs. ELF and APK 16 KiB alignment checks pass.
  Synthetic input tests cover stable device/finger identity, safe-area letterboxing,
  invalid contacts, capacity, cancellation and analog boundaries.
- **PLANNED:** connect an observed GE drawing subset and guest controller services.
  The 211-command initialization stream and one clear primitive have executed;
  no menu or displayed scene is verified. **VERIFIED:** the official API 37 x86_64 / 16 KiB AVD installs
  and launches the host, presents Vulkan pixels, handles touch and a virtual
  controller (including held disconnect), survives three Home/resume cycles and
  continues rendering over a subsequent 30-second interval. This is synthetic
  host execution. **BLOCKED:** physical ARM64 GPU/controller validation requires
  attached hardware. Game drawing and menu input remain unimplemented; the
  milestone is not ready to advance to stock combat.

The following detailed startup sequence is historical; see the
[current startup checkpoint](003-boot-sequence.md) for the latest 504-root
native evidence and the separately verified synthetic timeout work.

The event scheduler now queues both observed worker waits, with checked FIFO
wakeup, cancellation and output ownership. The explicit research idle producer resumes the graphics thread after one
VBLANK and completes the first GE initialization list and the stock display-mode wait
after two VBLANK handler returns. No rendering is claimed.
The 323-root startup probe also passes guarded graphics object methods, six
checked writebacks and matrix-state setup. After a terminal
diagnostic captured target `0x08AC39A8` at call site `0x08AC2C00`, exact-input
slot review and synthetic regressions permitted that single target. Native
execution reaches the method and returns through `0x08AC2C08`. A subsequent
checked-slot mapping at `0x08AC7358` executes graphics memory setup and returns;
the checked method at `0x08AC757C` and three guarded resource-query sites now
return and complete layout setup. The cleanup helper's empty-list path returns;
the checked next state callback `0x08862200` now executes and reaches a
512 KiB writeback within its live partition. The next stop captures matrix
method `0x08AC3CD8` at the terminal guard `0x08AC3DF0`.
The cleanup callback remains terminal and has not executed. See the
[guarded diagnostic](../research/startup-indirect-2026-10-22.md).
See [continued coverage](../research/ge-lists.md).

Historical validation at that checkpoint: 70 Python tests, 18 integrated CTest suites, Android ARM64
cross-compilation and synthetic APK build/signature/alignment checks pass.
Raw traces, translations, APKs and debug keys remain local.

Current Linux source validation: 91 Python tests and 24 CTest suites. Android
build/AVD results above are prior evidence, not reruns in this cloud workspace.

## Exit evidence

Require advancing display lists, correct visible menu rendering, working input,
and bounded memory/resource lifetime on a real Android device. Complete Milestone
003's title-screen gate only after that screen is actually reached and verified.
Synthetic graphics tests, cross-compilation, callback registration and headless
startup alone do not meet either visual gate. Publish reviewed results only;
captures, game-derived translations and logs remain under ignored `local/`.

**2026-11-21 research update:** the isolated exact-ISO PortableKit interpreter
with a real ATRAC decoder and pinned Vulkan backend captured a visible Bandai
Namco Games opening logo. The synthetic clear/readback contract also passed.
A later bounded movie transition remained black and stopped at the missing
`scePsmfPlayerGetCurrentPts` service. The opening logo is not the Tekken title
or a gameplay frame; this milestone's menu/game-rendering gate stays open. See the
[strategy comparison](../research/interpreter-first-bring-up-2026-11-21.md).

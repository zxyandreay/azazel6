# Azazel6 technical knowledge base

Reviewed 2026-12-21. Evidence labels apply to individual claims:

- **VERIFIED:** inspected source/bytes or reproduced execution/test in this project.
- **DOCUMENTED:** reported by a reference project, not reproduced here.
- **HYPOTHESIS:** an explanation or expectation requiring an experiment.
- **PLANNED:** a design not implemented.
- **BLOCKED:** progress requires a named prerequisite.

**Current checkpoint:** a signed Android ARM64 hybrid APK contains two reviewed
Tekken 6 AOT functions and an interpreter fallback. The latest package
installed and executed both native functions once each plus interpreter
fallback beyond the previous 100,000-dispatch bound on an ARM64-translating
x86_64 emulator. The current device run continued through profile creation,
the actual main menu, Arcade Battle character selection and a live Stage 1
Lars-versus-Panda match. Start, Cross, D-pad Right and Square reached the
game's checked PSP input buffer. Start opened the in-fight Pause Screen,
Cross resumed play and Panda's health shortened during Square input.
Panda then took the first round; the game started round two and returned
to the main menu through Pause. Android Story Battle opened its roster and
Lars's narrative panel, then developed a frame gap exceeding seven minutes
before frame counting resumed.
An earlier hybrid APK rendered the game's opening logo. A later Windows run
used checked Start/Cross/D-pad input to reach profile creation, the main menu,
Arcade Battle character select and a live Alisa versus Panda match. Start
opened the in-fight pause menu. Android full-match completion, sustained performance
and physical ARM64 execution remain unverified. A subsequent Windows Story
Battle run selected the mode, its character roster and Lars's narrative
screens; Story combat has not been reached.
The later Windows hybrid passes movie Stop/Delete, a checked virtual-timer
operation and an ATRAC second-buffer query. It renders a character scene,
then later 3D fight scenes with `GAME OVER` text. The profile passes checked
timer stop/read calls; a second real Tekken function ran natively 108 times
in a clean 6,000,000-dispatch Windows hybrid. A separate controlled run logged
72 native hot-function calls and 5.20 billion interpreted instructions while
entering Arcade Battle. Secure savedata failed, and a causal player attack
remains unverified. See
[progress](project/progress.md),
[second-AOT continuation](research/hot-aot-vtimer-read-2026-12-12.md) and
[long-bound Android continuation](research/long-bound-input-shutdown-2026-12-14.md),
plus [controlled Windows Arcade Battle](research/arcade-battle-windows-2026-12-15.md)
and [Android Arcade navigation](research/android-menu-arcade-2026-12-21.md).
See also the [Android Story boundary](research/android-story-navigation-2026-12-21.md).

## Project

- [Vision and scope](project/vision.md)
- [Progress and compatibility](project/progress.md)
- [Roadmap](project/roadmap.md)
- [Milestone 001](milestones/001-project-foundation.md)
- [Milestone 002](milestones/002-native-bring-up.md)
- [Milestone 003](milestones/003-boot-sequence.md)
- [Milestone 004](milestones/004-graphics-input.md)

## Architecture

- [Overview, framework and runtime](architecture/overview.md)
- [Recompilation and guest memory](architecture/recompilation.md)
- [Android](architecture/android.md)
- [Renderer and performance](architecture/renderer.md)
- [Native ultrawide migration](architecture/ultrawide.md)
- [Moveset and mod design](architecture/mod-system.md)
- [Decision records](decisions/README.md)

## Research

- [Ghidra/Allegrex and optional REA workflow](research/reverse-engineering.md)
- [Source inventory and revisions](research/sources.md)
- [Executable and PSP imports](research/executable.md)
- [Startup imports and thread boundary](research/startup-imports.md)
- [UMD wait continuation and media prerequisite](research/umd-wait-continuation.md)
- [Dormant threads and StartThread boundary](research/dormant-threads.md)
- [Thread startup and bootstrap handoff](research/thread-startup.md)
- [Shared partition memory](research/partition-memory.md)
- [Resident module identity](research/module-identity.md)
- [Startup interrupt state](research/interrupt-state.md)
- [Startup coverage and reachability](research/startup-coverage.md)
- [Guarded constructor calls](research/constructor-calls.md)
- [Watched startup callback table](research/watched-callback-table.md)
- [Guarded startup vtables and callback boundary](research/startup-vtables-2026-11-18.md)
- [Volatile memory startup lock](research/volatile-memory.md)
- [Bounded AOT registration stack](research/aot-registration.md)
- [Guarded graphics startup continuation](research/startup-indirect-2026-10-22.md)
- [PortableKit compatibility and reuse](research/portablekit.md)
- [Interpreter-first bring-up comparison](research/interpreter-first-bring-up-2026-11-21.md)
- [First PortableKit hybrid AOT checkpoint](research/hybrid-aot-portablekit-2026-11-21.md)
- [First hybrid Android APK checkpoint](research/hybrid-android-apk-2026-11-22.md)
- [Android CancelWakeup continuation](research/cancel-wakeup-android-2026-12-02.md)
- [Movie-player current-PTS boundary](research/movie-current-pts-2026-12-03.md)
- [Shared movie-player current-PTS continuation](research/movie-player-bridge-2026-12-03.md)
- [Post-movie virtual timer and 3D scene](research/post-movie-vtimer-2026-12-10.md)
- [ATRAC second-buffer query and later 3D scene](research/post-movie-atrac-query-2026-12-10.md)
- [Post-game-over timer stop and later 3D scene](research/post-game-over-vtimer-stop-2026-12-12.md)
- [Longer hybrid boot, Android guest input and shutdown](research/long-bound-input-shutdown-2026-12-14.md)
- [Bounded Windows hybrid frame timeline](research/frame-timeline-2026-12-14.md)
- [Title prompt and guest controller input](research/title-input-2026-12-15.md)
- [Controlled Windows Arcade Battle](research/arcade-battle-windows-2026-12-15.md)
- [Windows Story Battle navigation](research/story-battle-windows-2026-12-21.md)
- [Android main menu and Arcade Battle navigation](research/android-menu-arcade-2026-12-21.md)
- [Android Story Battle navigation and no-frame boundary](research/android-story-navigation-2026-12-21.md)
- [Shared timer read and second native Tekken function](research/hot-aot-vtimer-read-2026-12-12.md)
- [Startup mutex ownership](research/mutexes.md)
- [Bounded semaphore signaling and deletion](research/semaphores.md)
- [Guarded formatter jump table](research/jump-tables.md)
- [Formatter callback boundaries](research/formatter-callbacks.md)
- [Current thread priority](research/thread-priority.md)
- [Current-thread VFPU attributes](research/thread-attributes.md)
- [Inactive virtual timers](research/virtual-timers.md)
- [Constructor coverage and FPU branches](research/constructor-coverage.md)
- [Guarded object dispatch](research/virtual-dispatch.md)
- [Coherent startup data-cache ranges](research/data-cache.md)
- [Callback ownership and exit registration](research/callbacks.md)
- [Post-constructor objects and exception boundaries](research/startup-objects.md)
- [Startup fixed memory pools](research/fixed-pools.md)
- [Startup language and confirm-button settings](research/language-mode.md)
- [Controller sampling settings](research/controller-settings.md)
- [RTC tick continuation](research/rtc-tick.md)
- [Startup event flags](research/event-flags.md)
- [Checked local media continuation](research/local-media-continuation.md)
- [Worker entry and immediate address guards](research/worker-dispatch.md)
- [Graphics memory startup boundary](research/graphics-memory.md)
- [GE callback ownership and VBLANK handoff](research/ge-callbacks.md)
- [VBLANK and display foundation](research/display-foundation.md)
- [Bounded GE control streams](research/ge-lists.md)
- [Dynamic code](research/dynamic-code.md)
- [Moveset findings](research/moveset-findings.md)
- [Open questions](research/open-questions.md)

## Development

- [Setup and builds](development/building.md)
- [Synthetic Android host probe](development/android-host.md)
- [Tekken 6 hybrid Android game build](development/android-game.md)
- [Testing and debugging](development/testing.md)
- [Coding standards and workflow](development/workflow.md)

Record guest addresses, file offsets and host pointers distinctly. Each new
investigation should include its question, pinned source, commands, observed
results, limitations and next experiment. Keep raw game-derived evidence local;
publish only reviewed summaries and independently authored tooling.

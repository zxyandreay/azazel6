# Roadmap

These are dependency-ordered research milestones, not delivery promises.

| Milestone | Outcome | Exit evidence |
| --- | --- | --- |
| 001 Foundation | Implemented | Pinned framework, validation, analysis, native entry slice, Android cross-build |
| 002 Native bring-up | Implemented: bounded native bootstrap and child execution | First import semantics, wider verified AOT coverage, bootstrap ABI, explicit failure boundaries |
| 003 Boot sequence | In progress: the PortableKit hybrid executes two verified Tekken functions as AOT on Windows and on a translated Android AVD, with interpreter fallback. The profile answers current PTS from the shared movie player, checked virtual-timer setup, stop and read from pinned kernel state, and the ATRAC second-buffer query from the loaded decoder ID table. A controlled Windows run reached the main menu, Arcade character select and a live Alisa-versus-Panda match; Start opened its pause menu. The current Android run reached profile creation, the actual main menu, Arcade character select and a live Stage 1 Lars-versus-Panda match with one native call to each reviewed function. Panda took the first round, round two began, and Pause returned to the main menu. Android Story Battle then rendered its intro, roster and Lars narrative panel before a frame gap exceeding seven minutes; frame counting later resumed. Secure profile saving failed at mode 13. The primary AOT lane has a separate missing-function stop. Full-match completion, Story combat and further modes remain unverified. | Kernel threads, scheduler, I/O, module loading and menu progression |
| 004 Graphics/input | In progress: [interrupt/display/GE foundation](../milestones/004-graphics-input.md), synthetic Android host probe and genuine hybrid game APK. The Windows hybrid rendered a controlled Arcade Battle match after menu and roster selection. A translated-AVD run proved Start/Cross/Right/Square reach checked guest `sceCtrl` memory and rendered the game's main menu, Arcade roster and live fight. Panda's health fill declined during Square input and the first round completed. Story intro, roster and narrative screens also rendered before a prolonged frame gap; frame counting later resumed. Physical-device behavior and repeatable full-match play remain unverified. | GE/Vulkan correctness, menus, gamepads and multitouch |
| 005 Stock combat | Planned | Character selection, training, advancing simulation, audio and stable stock matches |
| 006 Ultrawide | Planned | Verified 3D projection and semantic HUD ownership, round-win matrix |
| 007 Textures/mod platform | Planned | Compatible texture keys, safe resource packages, conflict management |
| 008 Native movesets | Planned | Lifetime-safe table/data ownership, one validated move before Jin8 expansion |
| 009 Android optimization | Planned | Device profiling, frame pacing, bounded memory and long-session stability |
| 010 Public readiness | Planned | Import/install UX, saves, compatibility matrix and distribution review |

Do not migrate gameplay modifications before unmodified combat works. Dynamic code
discoveries can change the split between milestones 002 and 003. Record those
changes in progress and architecture notes rather than claiming static analysis
proved there are no overlays.

The observed VBLANK/GE startup dependency means Milestone 004 integration must
begin before Milestone 003's title-screen gate can close. Neither gate is waived;
the current handoff is documented with exact execution evidence.

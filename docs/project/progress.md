# Progress and compatibility

**2026-12-21: Milestone 002 implemented; Milestones 003 and 004 in progress.**
Windows Arcade Battle and pause are verified. Android reached the main menu,
Arcade roster and a live Stage 1 Lars-versus-Panda match, including
pause/resume and checked fight input. Panda took the first round and the
second began; full-match completion remains open. See
[current checkpoint](../milestones/003-boot-sequence.md),
[foundation evidence](../milestones/001-project-foundation.md) and
[next milestones](roadmap.md).

The latest tested signed ARM64 APK executed two reviewed Tekken AOT functions
once each and interpreted uncovered code on an x86_64 emulator with ARM64
translation. The guest received virtual Start and Cross through its checked
`sceCtrl` buffer and rendered profile creation, the main menu, Arcade
character select and a live Stage 1 match. Its scoped
CancelWakeup handler also cleared 17 pending wakeups in an earlier run and
accepted an observed call with interrupts disabled. An earlier fontless
hybrid APK rendered the actual opening logo. A later Windows run captured the
`PRESS START BUTTON` prompt and observed Start/Cross in `user_main`'s checked
PSP input buffer. Windows menu and Arcade Battle are now verified; Android
full Android match behavior and physical ARM64 behavior remain unverified. A shared
movie-player bridge passes the former current-PTS stop
on Windows. A later 2,000,000-dispatch run measured one native AOT call and
986,736,297 interpreted instructions, observed movie Stop/Delete near its
header end timestamp, then stopped at missing `ThreadManForUser::0x542AD630`.
The checked virtual-timer continuation passed that stop and captured a
rendered character in a 3D scene after 1,348,197,924 interpreted instructions.
A shared ATRAC second-buffer query then passed that strict stop; the next
2,000,000-dispatch capture showed a different character and stage with
`GAME OVER` text after 1,351,376,128 interpreted instructions. The primary
AOT lane has a separate missing-function boundary. A longer Windows run
reached `sceKernelStopVTimer`; a checked handler passed two observed calls,
recorded one native AOT entry and 2,224,734,178 interpreted instructions,
then reached its 3,000,000-dispatch bound with another 3D `GAME OVER` scene.
A subsequent checked VTimer read passed repeated calls and reached a
4,000,000-dispatch bound. A second reviewed Tekken function then executed
natively 72 times in the exact-ISO Windows hybrid alongside the AOT entry and
2,691,037,391 interpreted instructions. A later 6,000,000-dispatch run logged
108 hot native calls and 4,303,411,260 interpreted instructions, exiting
cleanly after the profile matched PortableKit's network shutdown. Its final
frame was black. A later controlled Windows run used checked input to reach
profile setup, the actual main menu, Arcade Battle character selection and a
live Alisa versus Panda match. Start opened its pause menu. The run logged one
native entry call, 72 native hot-function calls and 5,202,154,359 interpreted
instructions. Secure profile save failed at unsupported savedata mode 13;
other modes and repeatable player attacks remain open. See
[Arcade Battle evidence](../research/arcade-battle-windows-2026-12-15.md).

The current Android hybrid run logged one native entry call and one native
hot-function call after exact ISO/ELF validation and continued through profile
creation, the actual main menu, Arcade character select and a live Stage 1
Lars-versus-Panda match. Start opened the in-fight Pause Screen, Cross resumed
play, D-pad Right and Square reached checked guest input, and Panda's measured
health fill declined during Square input. Repeated multi-second frame gaps
make sustained performance an open question. Secure profile saving still
fails explicitly at mode 13. See
[Android Arcade evidence](../research/android-menu-arcade-2026-12-21.md).

Panda subsequently took the first Android Arcade round, and the game began
round two with reset health and timer. Pause returned to the main menu through
the game's unsaved-progress confirmation. Story Battle then opened its intro,
character roster and Lars's first narrative panel. Several Cross presses
reached guest input, but the panel did not visibly advance. The app remained
alive while the frame watchdog reported more than 426 seconds without a new
frame after frame 4339. A later watchdog entry counted 4443 frames, showing
that presentation resumed; no later Story scene was confirmed. See
[Android Story boundary](../research/android-story-navigation-2026-12-21.md).

Two further bounded Windows hybrid runs selected Story Battle from the main
menu. One reached its character roster and the other confirmed Lars and
advanced his story dialogue. The runs recorded one native AOT entry each,
40 and 41 native hot calls, and 5.07 and 5.03 billion interpreted
instructions, respectively. Story combat was not reached. See
[Story Battle evidence](../research/story-battle-windows-2026-12-21.md).

A separate bounded frame timeline sampled the Windows hybrid game target every
600 presented frames: actual 3D `GAME OVER` at frames 6,000 and 6,600,
followed by black samples from 7,200 through 10,800 while the guest continued.
See [timeline evidence](../research/frame-timeline-2026-12-14.md).

| Area | Status |
| --- | --- |
| Repository source, licensing, docs, CI | Implemented |
| Locked framework fetch | VERIFIED reproducible sparse checkout |
| Windows framework build/regressions | VERIFIED, three suites passed |
| Python/profile tools | VERIFIED, 114 cases passed locally on 2026-12-15, including media validation, guest execution watchdogs, exact-site VFPU lowering guards, hybrid AOT admission/counter refusals, host-crash classification, pinned font admission and movie-trace switch isolation |
| Semantic aspect math | VERIFIED native contracts passed |
| Startup HLE / returning imports | VERIFIED synthetic contracts and 29 integrated native CTest suites, including exact AV module IDs and duplicate-load state |
| Thread lifecycle | VERIFIED create/start/exit/delete and exit-status queries, copied arguments and service-boundary priority scheduling and strict-priority changes; VFPU attributes are supported at creation and by later addition/removal |
| Mutex lifecycle | VERIFIED creation, recursion, ownership, deletion and owner exit; source-only lightweight-mutex creation initializes the guest workarea; waits/timeouts and later lightweight-mutex operations remain rejecting |
| Semaphore lifecycle | VERIFIED synthetic creation, FIFO/priority waits, positive-count signaling, overflow checks, deletion wakeups and priority handoff; nonpositive signaling and timeouts remain unsupported; see [contracts](../research/semaphores.md) |
| Virtual timers | VERIFIED inactive object creation/deletion; active clocks and callbacks remain unimplemented |
| Startup thread delay | VERIFIED synthetic observed 96,000-us non-callback delay, with documented reference 10-us overhead on the shared idle timeline; other durations and runnable CPU accounting remain unsupported |
| Clock conversion | VERIFIED unsigned immediate and pointer-form microsecond conversion, including null-first output semantics, with atomic live-caller-stack validation; no time advancement |
| System-time query | VERIFIED low and wide microseconds plus current Hcount from the explicit guest timeline, including GE interrupt reads, sub-microsecond truncation and wrap; reads do not advance time; runnable CPU time remains unmodeled |
| Power services | VERIFIED immutable nominal startup PLL/CPU/bus reads at 222/222/111 MHz plus owned callback-slot registration and queued initial `0x10E4` notification; delivery, host clocks, clock transitions and timing rescale remain unimplemented |
| Controller settings | VERIFIED runtime-local idle-cancel thresholds, VBLANK sampling configuration and digital/analog mode transitions; one guest pad read consumes a VBLANK-produced snapshot |
| Startup device control | VERIFIED source-only `fatms0:` callback ownership registration with checked live-stack input; no host path, media state, capacity, file or callback delivery |
| Startup WLAN identity | VERIFIED one fixed locally administered unicast address copied only to a checked live caller stack; no host networking or connectivity |
| UMD activation / media | VERIFIED exact-hash read-only ISO admission, checked title/region and file extents, real sector query and handle closure; omission preserves empty-drive timeouts |
| Idle timeouts | VERIFIED synthetic deadlines ordered with LCD edges, batched timeout/display wakeups, priority selection, subframe event budgets and preserved thread context; no runnable CPU time or callback delivery; see [ADR-0004](../decisions/ADR-0004-bounded-idle-timeouts.md) |
| UMD continuation | VERIFIED native media-worker completion and UID deletion with actual disc data; startup advances to a new guarded callback; see [local media evidence](../research/local-media-continuation.md) |
| Callbacks | VERIFIED inactive ownership, deletion and exit registration; delivery remains unimplemented |
| Data-cache ranges | VERIFIED checked coherent startup RAM operations; bounded live-partition writebacks through 512 KiB, canonical VRAM writebacks, exact null/0x40 and null/0x80 writebacks, and reviewed four-line file data; code/alias/unowned ranges reject |
| Shared guest memory | VERIFIED non-overlapping stack/heap ownership, allocation/free/alignment |
| Volatile memory | VERIFIED synthetic mode-zero try-lock and unlock with runtime-owned state, checked live-partition outputs, busy and invalid-mode errors; exact-input native startup completes one try-lock. Blocking lock and suspend/resume remain unsupported; see [evidence](../research/volatile-memory.md) |
| Fixed pools | VERIFIED single-block creation, immediate allocation, free/delete and shared ownership; multi-block/waiting services remain rejecting |
| Language settings | VERIFIED explicit English/Cross defaults, checked runtime-local get/set and caller-stack system button preference query; no host locale dependency |
| Event flags | VERIFIED create/delete, set/clear, polling, queued waits, FIFO wakeups and cancellation; timeouts remain rejecting |
| Graphics memory | Primary AOT lane: VERIFIED immutable EDRAM size/base queries backed by allocated guest VRAM; first native VRAM clear verified; general GE rendering remains unimplemented in that lane |
| Framebuffer readback | Primary AOT lane: VERIFIED synthetic CPU RGBA snapshot in all four framebuffer formats, checked strides/latches and GE-clear integration; native probe now captures current scanout locally as RGBA/PPM. Its 51-frame checkpoint is uniformly black; the separate PortableKit hybrid has rendered the opening logo |
| GE callbacks/control lists | VERIFIED synthetic bounded FIFO/stalls/control flow and guarded SIGNAL/FINISH delivery; real initialization EnQueue/ListSync and completed-work DrawSync return; written live-partition submissions/FINISH bridge and bounded RGB565 clear sprites tested; general draws and asynchronous producers remain unimplemented |
| VBLANK | VERIFIED real-input registration/enable and four-word handler AOT coverage; synthetic owned delivery and full context restoration |
| Display foundation | VERIFIED synthetic LCD phases, checked framebuffer latches and integrated interrupt/wait ordering; real startup executes four VBLANK handlers, SetMode and next-edge WaitVblankStartCB with inactive callbacks under bounded idle events; runnable guest-time accounting remains unimplemented |
| ULUS10466 validation | VERIFIED exact local hash/ELF match |
| Reverse-engineering tools | VERIFIED native Windows Ghidra 12.1.3 / Allegrex v21.4 headless import, 45 instruction-byte checks and advisory decompilation; reusable local evidence wrapper. REA's documented gate rejects missing separate ABI metadata; no REA execution claimed. See [workflow](../research/reverse-engineering.md) |
| PortableKit reuse | VERIFIED pinned exact-ISO Windows hybrid AOT/interpreter build reached the Bandai Namco Games opening logo. The profile binds current PTS to the one authoritative movie player, checked SetVTimerTime, StopVTimer and GetVTimerTime to pinned timer state, and `sceAtracIsSecondBufferNeeded` to the pinned loaded ATRAC ID table. A 3,000,000-dispatch idle capture showed a 3D fight scene under `GAME OVER`; a later two-function run reached 6,000,000 dispatches with one native entry call, 108 native hot-function calls and 4,303,411,260 interpreted instructions. It stopped cleanly at its bound after the profile matched PortableKit's adhoc shutdown; its final capture was black. A later controlled Windows run navigated the menu and Arcade Battle character select, rendered Alisa versus Panda and opened the fight pause menu, with 72 hot native calls and 5,202,154,359 interpreted instructions. Secure savedata mode 13 failed. GE depth alias/completion and wider ATRAC ID-pool behavior remain unresolved. The primary AOT lane is unchanged. See [long-bound continuation](../research/long-bound-input-shutdown-2026-12-14.md). |
| Module and imports | VERIFIED GP and 268 imports in 30 libraries |
| Full exploratory generation | VERIFIED 1,015 local units; not fully compiled |
| Native entry execution | VERIFIED 1,134 reviewed roots / 65,487 words. Calendar/libc time, checked virtual paths, callback targets, bounded cache writebacks, mode-zero volatile-memory try-lock, fixed system-language query, two exact-site `vi2uc.q` conversions and three scoped AV module requests execute. Guest-written callback and object vtable targets have exact source guards. Further inspected direct helpers and an object-update chain execute after the checked sibling tails. The next stop is missing direct function `0x0886546C`. One VBLANK controller read, sixteen display frames, fifteen GE lists and zero nonblack pixels. See [continuation evidence](../research/startup-vtables-2026-11-18.md#following-direct-helper-and-object-update). |
| Exception boundaries | VERIFIED 55 generated BREAK sites retain terminal stops; no exception delivery or syscall fallback |
| Android ARM64 build | VERIFIED framework, math, startup HLE and expanded primary entry probe compiled/linked; the two-function hybrid APK built, signed, installed and executed the native entry and hot function once each with interpreter fallback under x86_64 ARM64 translation. The current APK rendered menu, roster and live 3D Arcade Battle pixels; Panda took one round and round two began. Full-match behavior and physical ARM64 remain unverified. |
| Linux execution | VERIFIED startup-object, fixed-pool, language and event-flag checkpoints passed hosted CI |
| Android host APK | VERIFIED synthetic SDL/Vulkan probe and separate signed ARM64 genuine hybrid APK. The latest device-tested package includes shared movie-player PTS, checked virtual-timer setup/stop/read, ATRAC query and two exact Tekken native AOT functions with interpreter, ISO, FFmpeg, Vulkan and pinned fallback font. On an API 37 x86_64 AVD with ARM64 translation and 3 GiB guest RAM it revalidated the inputs, logged `native_aot_entry_calls=1` and `native_hot_aot_calls=1`, and rendered the actual main menu, Arcade roster and live Stage 1 match. The launcher has an original crimson mark, dark splash and condensed system text. Physical ARM64 remains untested. See [Android Arcade navigation](../research/android-menu-arcade-2026-12-21.md). |
| Host input | VERIFIED synthetic touch identity, stock coordinate and analog contracts; SDL gamepad/touch adapter compiled. A translated-AVD game run delivered Start `0x00000008`, Cross `0x00004008`, D-pad Right `0x00000020` and Square `0x00008000` through the shared `sceCtrlReadBufferPositive` handler into checked guest memory. Start opened in-fight Pause and Cross resumed play. Panda's health fill shortened during Square input; repeatable combat effects and physical controller behavior remain unverified. |
| Android virtual device | VERIFIED official emulator API 37 x86_64 / 16 KiB and API 35 x86_64 / 4 KiB: APK installation, Vulkan pixels, touch, virtual controller, navigation overlays, three Home/resume cycles and 30-second advancing-frame intervals; API 35 setup limitations documented |
| Physical Android device | BLOCKED: no physical ARM64 device/controller attached; hardware GPU/input behavior unverified |
| Game boot/combat/graphics/audio/input | The PortableKit hybrid rendered the Bandai Namco Games opening logo on Windows and an earlier Android package. The Windows hybrid reaches controlled Arcade Battle gameplay and pause. The latest Android APK executed two AOT functions with interpreter fallback, received Start/Cross/Right/Square and rendered profile, main menu, Arcade roster and a live Stage 1 match. Pause/resume worked, Panda's health fill declined during Square input, and Panda took the first round. Story Battle rendered its roster and Lars's narrative panel before a prolonged frame gap; frame counting later resumed. Full-match completion, repeatable combat, audio output and physical guest controls remain unverified. The primary AOT lane still stops at a missing direct function. |
| Ultrawide gameplay hooks / moveset packages | PLANNED; reference research only |

Supported game-input identity is limited to the exact USA decrypted baseline.
No other region, patched executable or runtime memory layout is accepted. Runtime
module loading, full HLE, code/data classification and correct bootstrap semantics
remain the main bring-up dependencies. Native performance has not been compared
with PPSSPP, and Jin8 freezes are not fixed.

The [graphics/input foundation](../research/display-foundation.md) is implemented.
Milestone 003 remains open until title boot is verified; this is an observed
dependency transition, not a claim that boot or rendering is complete.

**2026-10-25 supplemental exact-EBOOT static checkpoint:** The callback address
source at `0x088610EC`/`0x088610F4` was verified across a non-likely BLEZ delay
slot with an exact-word witness and refusal tests. Its original static-only
limitations are preserved in [exact callback evidence](../research/callback-08862338.md);
the 2026-10-27 native checkpoint above supersedes its execution status.

**2026-10-22 supplemental source checkpoint:** A new bounded, fail-closed
`tools/inspect_root.py` candidate-root inspector and synthetic regression
tests were added for the next direct helper `0x08ACD010`. The tool never
edits `startup.json`, runs recompilation or claims game boot. Python syntax
checks and isolated mock-dependency contract checks were performed in a remote
Linux environment; the full repository suite, exact-EBOOT inspection, native
probe, Android SDK builds and AVD runs were **not available** in that environment.
The previously verified game execution and graphics boundaries above are
unchanged.

**2026-11-21 optional whole-host comparison:** At this earlier checkpoint, VERIFIED exact-ISO interpreter
execution against pinned PortableKit reached a visible Bandai Namco Games
opening logo in a bounded Windows Vulkan capture after 188 VBLANKs and 103 GE
enqueues. A larger bounded pass reached a black movie transition at the next
strict `scePsmfPlayerGetCurrentPts` barrier after 657 VBLANKs and 337 GE
enqueues. At that checkpoint, no Tekken title, gameplay frame or Android game
execution was established. PortableKit's ATRAC ID-pool and GE completion approximations keep
this diagnostic, while the primary AOT implementation remains intact. Broad
generation produced 1,015 units with 62,036 unsupported sites, so a full
compile has not been justified. See the
[measured strategy comparison](../research/interpreter-first-bring-up-2026-11-21.md).

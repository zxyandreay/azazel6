# Azazel6

**An independent, unofficial project researching a standalone native Android
ARM64 port of Tekken 6 for PSP.** Azazel6 recompiles reviewed Allegrex/MIPS
functions ahead of time and uses a PSP interpreter for uncovered code. Users
must supply compatible files from their own game copy.

**Status (2026-12-21): a genuine hybrid Android ARM64 debug APK is built,
signed and installed; Milestones 003 and 004 remain in progress. The Android
game reached profile creation, its main menu, Arcade Battle character select
and a live Stage 1 Lars-versus-Panda match on an ARM64-translating emulator.
Panda won the first round and a second round began. Android Story Battle
reached Lars's first narrative panel, then had a frame gap exceeding seven
minutes before frame counting resumed.
A controlled Windows hybrid run reached an actual Alisa-versus-Panda match.
Story Battle also opens its roster and Lars narrative path on Windows.
Long-session Android gameplay and physical ARM64 behavior remain unverified.** The APK
links two reviewed Tekken 6 USA functions as ARM64 code into the shared
PortableKit interpreter, PSP kernel, ISO, FFmpeg and Vulkan runtime. It
contains no game files. On an x86_64 emulator with ARM64 translation and 3 GiB
guest RAM, the latest APK validated the exact game input, executed the native
entry and second hot function once each, and continued through the menu and
Arcade roster and live fight with interpreter fallback. Virtual Start, Cross,
D-pad Right and Square reached the game's checked PSP input buffer. Start
opened the in-fight Pause Screen; Cross resumed play. Panda's health bar
shortened during a Square press. An earlier hybrid APK rendered the actual
Bandai Namco Games opening logo on the same translated emulator. No run
establishes physical ARM64 device behavior or sustained playable performance. See
the [Android menu and Arcade evidence](docs/research/android-menu-arcade-2026-12-21.md).

## What works

- Exact executable fingerprint and bounded ELF validation for Tekken 6 USA.
- Sectionless PSP module/GP discovery and 268-import inventory.
- Pinned Yakumo/PSPRecomp framework fetch, native builds and regression tests.
- Two reviewed Tekken 6 functions compiled for Windows and Android ARM64. The
  second ran natively 72 times on Windows and once on the translated Android
  emulator; both share interpreter fallback and one PortableKit runtime.
- Exact-ISO Windows hybrid execution with one native AOT call. An earlier run
  captured the opening logo. A shared movie-player PTS bridge passed the
  prior strict import stop; a later run measured 986,736,297 interpreted
  instructions and 10,573 current-PTS calls, then observed movie Stop/Delete
  near the PSMF end timestamp. A checked virtual-timer continuation passed the
  next strict stop and rendered a character in a 3D game scene. A shared ATRAC
  query bridge then passed the sound-thread stop. A checked StopVTimer
  continuation passed two later timer stops; the 3,000,000-dispatch Windows
  run measured 2,224,734,178 interpreted instructions and captured a different
  3D fight scene under `GAME OVER` text. A later checked VTimer read advanced
  to a four-million-dispatch bound; the two-function Windows AOT run retained
  interpreter fallback and strict HLE. A later six-million-dispatch run logged
  108 native hot-function calls and 4.30 billion interpreted instructions and
  exited cleanly after the profile matched PortableKit's network shutdown.
  A separate bounded frame timeline captured 3D `GAME OVER` at presented
  frames 6,000 and 6,600, then black targets at samples from 7,200 through
  10,800; the guest kept running. See the
  [frame timeline](docs/research/frame-timeline-2026-12-14.md).
  A later controlled run entered the main menu, selected Alisa in Arcade
  Battle, rendered a live match against Panda, and opened its pause menu with
  Start. It logged one native entry call, 72 native hot-function calls and
  5.20 billion interpreted instructions. The profile save failed at
  unimplemented secure savedata mode 13. See the
  [Arcade Battle evidence](docs/research/arcade-battle-windows-2026-12-15.md).
- A signed Android ARM64 hybrid debug APK with exact input checks, strict HLE,
  FFmpeg decoding, Vulkan rendering and a pinned fallback CJK font. Both AOT
  counters and interpreter fallback ran on a 3 GiB ARM64-translating x86_64
  emulator. The game rendered profile creation, the main menu, Arcade Battle
  character select, Stage 1 VS loading and a live Lars-versus-Panda match.
  A virtual controller delivered Start, Cross, D-pad Right and Square to the
  game's `sceCtrl` buffer. Start opened Pause; Cross resumed the match.
  Panda's visible health declined during Square input. Full-match completion and
  repeatable full-match control remain unverified. The first round later
  completed with Panda taking a round; the game started round two and
  returned to the main menu through Pause. See the
  [Android Arcade checkpoint](docs/research/android-menu-arcade-2026-12-21.md).
- Windows exact-ISO title, profile, main-menu and Arcade Battle navigation:
  Start, Cross, D-pad and Square reached `user_main`'s checked PSP controller
  buffer. D-pad changed the character selection; Start opened the in-fight
  pause menu. A causal player attack and modes beyond Arcade and Story remain
  unverified.
- Story Battle was selected from the main menu and reached its character
  roster and Lars narrative panels in two bounded Windows hybrid runs. A Story
  fight has not been reached. See
  [Story Battle evidence](docs/research/story-battle-windows-2026-12-21.md).
- On Android, Story Battle opened from the main menu, showed its character
  roster and Lars's first narrative panel. Later Cross presses reached guest
  input, but the panel did not visibly advance; the run developed a prolonged
  frame gap before frames resumed. See the
  [Android Story boundary](docs/research/android-story-navigation-2026-12-21.md).
- An original crimson launcher mark and dark Android splash theme with
  condensed system text; game menus and artwork are unchanged.
- A separate primary AOT research lane with bounded thread, display/VBLANK and
  GE startup contracts. It has not reached a visible game frame.
- Tested semantic HUD aspect mathematics, with no gameplay hooks installed.
- A separate synthetic Android Vulkan/input/lifecycle diagnostic APK; its
  results are not game-execution evidence.

The long-term product is a dedicated Android application. Startup still needs
correct movie-player, ATRAC, GE and kernel behavior. Performance relative to
PPSSPP is unmeasured. Physical Android hardware, game audio and sustained
Android combat remain unverified.

**Current limits:** the latest Android run reaches live Arcade Battle,
pause/resume and a completed first round, but the translated emulator is
very slow and a full match has not been completed. Story Battle reaches
Lars's first narrative panel but later has a frame gap exceeding seven
minutes, after which frame counting resumed. Secure
profile saving and other Android game modes remain open. A player Square
press coincided with measured Panda health loss; full combat controls still
need repeatable tests.
The primary AOT lane is maintained separately and still stops at a missing
direct function. See [progress](docs/project/progress.md) and the
[second-AOT continuation](docs/research/hot-aot-vtimer-read-2026-12-12.md).

## Start without game files

Prerequisites: Git, Python 3.10+, CMake 3.22+, a C++20 compiler. On Windows use
Visual Studio 2022 Build Tools with Desktop development with C++.

```sh
python -m unittest discover -s tests -v
cmake -S . -B local/build/native
cmake --build local/build/native --config Release --parallel 2
ctest --test-dir local/build/native -C Release --output-on-failure
```

Add the framework and its tests:

```sh
python tools/framework.py fetch
cmake -S . -B local/build/all -DAZAZEL6_FRAMEWORK=ON
cmake --build local/build/all --config Release --parallel 2
ctest --test-dir local/build/all -C Release --output-on-failure
```

For your own decrypted EBOOT, run `python tools/analyze.py local/game/EBOOT.BIN`.
See [building](docs/development/building.md) for analysis, generation and the
native probe, and [hybrid Android build](docs/development/android-game.md) for
the signed game APK. Game inputs, generated translations, APKs and local reports
must remain under ignored paths. No game files are distributed.

The [Android host probe](docs/development/android-host.md) is a separate
synthetic Vulkan/input diagnostic. Its APK does not run Tekken 6.

## Project knowledge

- [Documentation index](docs/README.md)
- [Progress and compatibility](docs/project/progress.md)
- [First hybrid Android APK evidence](docs/research/hybrid-android-apk-2026-11-22.md)
- [CancelWakeup Android continuation](docs/research/cancel-wakeup-android-2026-12-02.md)
- [Movie-player current-PTS boundary](docs/research/movie-current-pts-2026-12-03.md)
- [Shared movie-player continuation](docs/research/movie-player-bridge-2026-12-03.md)
- [Post-movie 3D scene and ATRAC boundary](docs/research/post-movie-vtimer-2026-12-10.md)
- [ATRAC query and later 3D scene](docs/research/post-movie-atrac-query-2026-12-10.md)
- [Controlled Windows Arcade Battle](docs/research/arcade-battle-windows-2026-12-15.md)
- [Windows Story Battle navigation](docs/research/story-battle-windows-2026-12-21.md)
- [Hybrid Android build instructions](docs/development/android-game.md)
- [Roadmap](docs/project/roadmap.md)
- [Milestone 001 evidence](docs/milestones/001-project-foundation.md)
- [Milestone 002 checkpoint and next task](docs/milestones/002-native-bring-up.md)
- [Architecture and boundaries](docs/architecture/overview.md)
- [Framework decision](docs/decisions/ADR-0001-framework-strategy.md)
- [Contributing instructions](AGENTS.md)

## License and independence

Original Azazel6 code is [MIT licensed](LICENSE). External code retains its own
notices; see [third-party provenance](THIRD_PARTY.md). No game executable, ISO,
generated game source, assets, private cheat payloads or mods are distributed.
Tekken and associated intellectual property belong to their respective owners.
Azazel6 is not affiliated with or endorsed by Bandai Namco or Sony.

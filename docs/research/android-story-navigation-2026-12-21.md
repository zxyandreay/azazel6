# Android Story Battle navigation and no-frame boundary

**VERIFIED, 2026-12-21:** after the live Android Arcade round, the game's
Pause Screen Return to Main Menu option and its confirmation returned to the
actual main menu in the same exact-ISO hybrid run. D-pad Down selected Story
Battle; Cross opened its real story introduction. A further Cross opened the
Story Battle character roster with Lars highlighted. Confirming Lars opened
his illustrated narrative panel. These are game screens rendered by the
signed ARM64 AOT/interpreter APK on the API 37 x86_64 AVD with ARM64
translation. The native AOT entry and second function had each executed once
at startup; all later game code continued in the shared runtime. This does
not establish a Story fight or physical ARM64 behavior.

The gamepad and Android key event paths delivered Cross as PSP bit
`0x00004000` at the checked `user_main` controller read (UID 258, guest PC
`0x08B89088`). Five later long-press Cross events were observed as guest
press/release transitions, but the captured Lars narrative panel stayed at
its first text page. A Back test and later Start test did not establish a
new story scene. The device intermittently presented black frames. The app
process remained alive. Its private log recorded `virtual_ms=2029086`, then
`virtual_ms=2474123` before the frame watchdog reported no new frame
after frame 4339 for at least 426.238 seconds. It said the scheduler had last
gone idle roughly the same duration earlier. A later watchdog entry reported
4443 frames and a new five-second gap, proving that frame counting resumed.
No later Story scene was captured. No strict missing-HLE report or Android
process crash was observed in that interval. The cause is open;
the evidence does not distinguish a guest loop, media/graphics wait or
translated-emulator host slowdown.

The earlier bounded Windows Story run reached later narrative text after a
Cross press, but no Story fight before its research bound. The Android result
therefore verifies mode entry, roster and Lars's first story panel, and
identifies a later progression boundary. A physical ARM64 device is not
attached for a performance or graphics comparison. The profile's secure
savedata mode 13 remains explicitly unsupported; the pinned crypto store
also requires console key material to produce secure PSP saves. Neither
condition is treated as a successful save.

Screenshots and the app-private runtime log are retained under ignored
`local/android-game/story-mode-upgrade-2026-12-21/`. The next focused test is
to reproduce the Story panel boundary with a bounded Windows input plan and
capture its guest PC/media state before changing HLE or renderer behavior.

# Android hybrid main menu and Arcade Battle navigation

**VERIFIED, 2026-12-21:** the signed ARM64 hybrid APK built from the current
main branch installed as an upgrade on the `Medium_Phone` API 37 x86_64 AVD
with ARM64 translation. The device retained the user-supplied ISO and prepared
ELF in app-private storage. This is an emulator result, not a physical ARM64
device result. The APK contains two reviewed native Tekken 6 functions and
shared interpreter fallback; it contains no game files.

The local APK is
`local/android-game/story-mode-upgrade-2026-12-21/azazel6-tekken6-hybrid-arm64-debug.apk`
(SHA-256 `ad27fa12a5ad7164761f47ca8401501568c185d1861cb9ef74f942887b4bafec`).
The local build report passed AArch64 ELF, 16 KiB load/ZIP alignment,
Android-29 imports and APK signature checks. Upgrade required the same
private debug key as the previously installed package; a newly generated
debug key failed Android's certificate match and was not used to replace the
installation. No game inputs or signing keys are tracked.

## Exact-input and native evidence

The app-private runtime log recorded the exact ISO SHA-256
`45e9eaa105afda7c44204909e7fa22321236c89158bd7d26b52aba2f2e0794c8`,
prepared ELF SHA-256
`60eb876806e8625161c24e65aab6d906fc9d5740777fbcfafe7ef0fa9920c01d`
and AOT source SHA-256
`e0ed418952c51032796ebc54584592a9f6075495229f6d12d5065f3186bcb55f`.
Strict HLE reported 268 game imports, 544 implemented handlers and zero
logging stubs. The native AOT counters reported one entry-function call and
one second-function call. The guest then progressed through game code not
covered by those two functions on the shared interpreter/kernel/ISO/media/
renderer runtime. This is actual native AOT dispatch with interpreter
continuation, not a synthetic Vulkan test or interpreter-only APK.

## Observed guest path

An emulated analog-capable gamepad delivered Start and Cross to `user_main`
(UID 258, guest read PC `0x08B89088`, return address `0x08ADFF2C`). The
checked PSP controller reads included `0x00000008` for Start and
`0x00004008` for Cross with Start still held. Captured app frames show:

1. The game's **Create a profile** screen after Start.
2. The profile character roster with Lars highlighted.
3. The game's data-install notice after its profile-save failure.
4. The actual Tekken 6 main menu and player card.
5. Arcade Battle's character roster with Lars highlighted.
6. Stage 1's **GET READY FOR THE NEXT BATTLE** and Lars-versus-Panda VS
   loading screen after character confirmation.
7. A live **Arcade Battle Stage 1** 3D match, with Lars and Panda in the
   arena, advancing timer, changing poses and health bars.
8. The game's **Pause Screen** after a fresh Start press. Cross resumed the
   live match.
9. A second round with both health bars reset, the timer back at 59 and one
   illuminated round marker for Panda after the first round completed.
   Start reopened Pause in round two, and the game's Return to Main Menu
   option and unsaved-progress confirmation led back to the actual main menu.

The profile save attempted `sceUtilitySavedata` mode 13
(`MAKEDATASECURE`), which the pinned runtime explicitly rejected with
`0x80110308`. The game continued with autosave off. This is an unresolved
persistent-save feature, not a successful import. Arcade loading later made
an observed savedata LIST request for `MYGHOST_LAR`; the guest continued.

## Controlled fight input

The first one-second Start pulses were too short to establish a fresh edge on
the slow translated emulator. The virtual pad also left the Android keyboard's
Enter/Start mapping held across disconnection. A standard Enter key down/up
cleared the guest state to `0x00000000`; a 15-second virtual Start hold then
logged `0x00000008` followed by `0x00000000` and opened the game's actual
Pause Screen. Cross logged `0x00004008` and resumed play. A D-pad Right hold
logged `0x00000020`. This establishes guest input delivery and pause/resume
in the live round. The repeated virtual-device reconnect artifact is not
evidence about a physical controller.

The Android virtual button labelled Square in this test generated PSP bit
`0x00008000` in `user_main` during the live match; its release returned to
zero. Before that press, a fixed 760-by-26-pixel crop of Panda's health bar
contained 752 pixels of the sampled green fill color `(79,224,177)`. The
capture during the press contained 721, and a later capture remained at 721.
Panda therefore lost visible health while the player's Square input was
delivered. This supports a landed player attack, although the sampled frames
do not identify the move or prove that every subsequent press lands. A second
Square press reached the guest again while Lars was knocked down; Panda's
measured health fill stayed at 721. We do not count that press as a hit.

**OPEN:** A completed full match, repeatable attack/movement effects across
multiple matches, further Android game modes, persistent saves, audio output
and physical ARM64 execution have not been verified. The translated emulator
had intermittent 5–6 second wall-time frame gaps during loading and slow
combat, so this run does not establish usable performance. The bounded
Windows hybrid separately rendered a live Arcade match and pause menu.

The private app log and diagnostic frames are retained only under the ignored
`local/android-game/story-mode-upgrade-2026-12-21/` directory. The next test
is to verify repeatable combat and a completed full match, then continue other
modes and address strict secure savedata mode 13 without fabricating a save.

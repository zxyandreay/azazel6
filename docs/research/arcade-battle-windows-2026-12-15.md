# Controlled Windows Arcade Battle checkpoint

**VERIFIED, 2026-12-15, Windows hybrid only.** A bounded run used the exact
Tekken 6 USA ISO (SHA-256
`45e9eaa105afda7c44204909e7fa22321236c89158bd7d26b52aba2f2e0794c8`)
and decrypted executable (SHA-256
`e0ed418952c51032796ebc54584592a9f6075495229f6d12d5065f3186bcb55f`).
The pinned PortableKit runtime remained the sole interpreter, kernel, media,
FFmpeg and Vulkan state. Two reviewed game functions were native Windows AOT;
uncovered instructions used the shared interpreter. No game files or captures
are committed.

The private four-frame input plan at
`local/title-to-profile-plan-2026-12-15.txt` tapped Start twice, then Cross and
Start through profile creation. The second Start at the title prompt opened
**Create a profile**. Cross entered the player-name keyboard, Start accepted
the default `PLAYER_NAME`, and Cross selected and confirmed Lars for the
profile. The attempted system save reached pinned `sceUtilitySavedata` mode 13
(`MAKEDATASECURE`), which returned `0x80110308` because it is unimplemented.
The game displayed save failure and disabled autosave; this is a real blocker
to persistent profiles, not a successful save. Another Cross dismissed the
data-install notice and opened the actual main menu. The menu showed Arcade
Battle, Story Battle, Ghost Battle, Challenge Battle, Network, Practice,
Profile, Gallery and Options. In an earlier bounded run one Down tap moved the
selection from Arcade Battle to Story Battle; Story itself was not entered.

In the 6,000,000-dispatch run, live Cross at presented frame 4,040 entered
Arcade Battle character select. One Right tap at frame 4,720 moved the roster
highlight from Lars to Alisa. Cross at frame 5,430 confirmed Alisa and the
game displayed Stage 1. At frame 6,240 the Vulkan target showed a live
**Arcade Battle** match: `PLAYER_NAME`/Alisa against Panda, a 47-second round
timer, health bars, animated fighters and a rendered 3D stage. Subsequent
captures show advancing time, hit effects and changing health. These frames
follow explicit menu and character-select input; the earlier idle-launch
`GAME OVER` scenes were not controlled play.

Square at frame 6,870 reached `user_main`'s checked PSP controller sample as
`0x00008000`, but the available frames do not prove a player move or hit was
caused by that tap. Start at frame 7,540 reached the same guest read as
`0x00000008`; frame 7,680 shows the in-fight **Pause Screen** with Return to
Game Play, Command List and Return to Main Menu. This verifies an actual
fight responding to a player button. A later Down tap reached the guest, but
the run hit its bound before pause-menu navigation was established.

The research-boundary report returned code 3 by design at 6,000,000 dispatches:
`native_aot_entry_calls=1`, `native_hot_aot_calls=72`, and
`interpreter_instructions=5,202,154,359`. The observer forwards the original
`sceCtrlReadBufferPositive` HLE once and logs the checked sample without
changing pad state. Observed reads came from `user_main` (UID 258), guest PC
`0x08B89088`, return address `0x08ADFF2C`, and caller return address
`0x088AA2E0`. Exact-executable static analysis also identified the input
update routine at `0x08ADFEF4`; the runtime samples and visual transitions
are the evidence for navigation.

**Open gates:** secure savedata, causal player combat moves, additional mode
entry, audio output, sustained match stability, and all Android title/menu/
combat behavior. The latest tested Android APK separately proved native AOT
and interpreter execution plus guest Cross delivery on an ARM64-translating
x86_64 AVD, but only opening-logo pixels were verified on an earlier Android
package. No physical ARM64 device was tested. Private logs, screenshots and
the input plan remain under ignored `local/`.

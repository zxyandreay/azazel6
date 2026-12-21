# Story Battle navigation on Windows

**VERIFIED, 2026-12-21, Windows hybrid only.** Two bounded runs revalidated
the exact Tekken 6 USA ISO and executable, then replayed the private profile
setup plan through the actual main menu. A checked D-pad Down tap at presented
frame 3,900 changed the highlight from Arcade Battle to Story Battle. Cross at
frame 4,260 entered Story Battle and rendered its introductory screen. At
frame 4,920 the game displayed the **Story Battle character roster** with
Lars highlighted. The first run remained there through its frame 9,720
capture and stopped cleanly at 6,000,000 dispatches: one native Tekken AOT
entry, 40 native hot-function calls, and 5,069,981,251 interpreted
instructions.

The second run confirmed Lars with Cross at frame 5,100. It rendered Lars's
story sequence and dialogue. Cross at frame 6,900 advanced the narrative text;
Circle at frame 6,600 and Start at frame 7,500 reached the checked PSP
controller buffer, but neither established a fight or a skip. The final frame
11,160 still showed a narrative panel. This run also stopped at its
6,000,000-dispatch research bound with one native entry, 41 native hot calls,
and 5,034,429,813 interpreted instructions. Both reports returned code 3
as the intended research boundary; neither was a title or game crash.

This verifies a second selectable game mode and its character-select/story
path. **Story Battle combat is not verified.** The separately documented
[Arcade Battle run](arcade-battle-windows-2026-12-15.md) did render a live
match and respond to Start with the fight pause screen. The profile's secure
save still reaches unsupported `sceUtilitySavedata` mode 13 and returns
`0x80110308`; no persistent profile or successful save is claimed. Android
Story Battle and Android gameplay remain unverified. All plans, logs and
captures are under ignored `local/` paths.

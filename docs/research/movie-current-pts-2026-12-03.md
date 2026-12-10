# Movie-player current-PTS boundary

**Later continuation:** the profile bridge passed this import in bounded
Windows game execution. See [shared movie-player continuation](movie-player-bridge-2026-12-03.md).

**VERIFIED, 2026-12-03:** a bounded exact-ISO Windows hybrid run reached
`scePsmfPlayerGetCurrentPts` (`0x3ED62233`) after the pinned PortableKit movie
player had opened and started the game's `opening.pmf`. One verified Tekken
entry function executed as native AOT; uncovered code ran in the shared
interpreter. No title screen or gameplay was reached.

## Reproduction and observed state

The profile probe now accepts `--trace-mpeg` only for an exact-ISO, bounded
`render-game` run. It still removes inherited runtime switches by default.
The local command used a 250,000-dispatch cap and `--require-aot`; output is
ignored under `local/portablekit-psmf-trace-2026-12-03/`:

```powershell
python tools/portablekit_probe.py render-game local/game/EBOOT.BIN --iso "<exact user-supplied ISO>" --build local/build/portablekit-vulkan --output local/portablekit-psmf-trace-2026-12-03 --require-aot --trace-mpeg --dispatches 250000
```

The exact ISO SHA-256 was
`45e9eaa105afda7c44204909e7fa22321236c89158bd7d26b52aba2f2e0794c8`.
PortableKit revision was `33800c4060c53f3233e08f8ab2cc4590a0872063`.
The trace recorded successful player creation, `SetPsmf` for a 480x272
one-video/one-audio-stream movie, `Start(mode=0)`, playing status `0x4`,
successful audio reads, and video data with PTS 0 then 6006. The missing
import was called with player pointer `0x090F9624` and output pointer
`0x090F9664` at guest PC `0x08B89258`.

The run stopped under strict HLE with `native_aot_entry_calls=1` and
`interpreter_instructions=117411193`. Its 960x544 Vulkan capture was uniformly
black. The observed video PTS proves the decoder had produced timestamps;
it does not by itself prove the required current-PTS return value or output
pointer semantics.

## Required runtime work

**DOCUMENTED:** [PPSSPP at pinned revision `a98c64d5`](https://github.com/hrydgard/ppsspp/blob/a98c64d5f0619c2bad80b1423ab467bb18d4c4eb/Core/HLE/scePsmf.cpp)
checks player and standby status, rejects a first-frame-less query, then
writes a 32-bit PTS when the output address is valid. This is reference
behavior, not a PSP hardware validation.

**BLOCKED in the current pinned PortableKit API:** its authoritative movie
`Player` table and `picture_pts` remain private in
`host/hle/hle_psmfplayer.cpp`, and the current-PTS import is not registered.
The game profile cannot implement the query without duplicating movie state.
A generic PortableKit handler or explicit player query API, with checked
guest output memory and invalid-status/no-frame tests, is the next runtime
change. After that, repeat the bounded exact-ISO run and inspect the next
strict stop and actual game pixels. ATRAC ID-pool and GE completion semantics
remain separate open issues.

This checkpoint does not establish Android execution of the new behavior,
movie completion, menus, combat, audio output or physical ARM64 behavior.

# ADR-0006: Bind current PTS against the pinned movie player

**Status:** Accepted for bounded hybrid research. **Date:** 2026-12-03.

## Context and decision

The exact-ISO hybrid run stopped at `scePsmfPlayerGetCurrentPts` after
PortableKit had decoded movie frames. The pinned runtime's authoritative
`Player` table and `picture_pts` are private to `host/hle/hle_psmfplayer.cpp`.
The game profile can bind a missing HLE NID, but its normal extension hook
cannot inspect that private player state. Duplicating a clock or returning
success unconditionally would mask a real movie-player contract.

Compile the unmodified pinned movie-player translation unit exactly once
through `profiles/tekken6/portablekit/psmf_player_bridge.cpp`. The profile
CMake file removes the upstream source entry from this one game target,
requires the expected source path, and compiles the bridge, which includes
that source. The external checkout remains pinned and clean. The bridge binds
only the Tekken profile's current-PTS NID and reads the existing `Player`
table; it creates no second movie player or clock. If the decoder is disabled,
the binding is not installed.

The handler follows the reference status/first-frame ordering and writes
the current 32-bit picture PTS only to a checked, aligned guest output word.
Missing player, not-ready player, absent picture, invalid output and
unrepresentable timestamp return explicit errors. The output remains
untouched on failure. No timing or rendering behavior changes are inferred
from the host clock.

## Alternatives and consequences

A profile-owned shadow timestamp would diverge from the decoder across seek,
pause, failure and lifecycle paths. A guessed success value would hide the
missing contract. Editing the reference checkout would violate the pinned,
read-only dependency rule. The bridge is a narrow build-time source seam,
but it depends on PortableKit's private C++ names. The revision/cleanliness
check, exact source-entry check and compilation make such a change visible.
If PortableKit later exposes a generic current-PTS handler or query API,
replace this bridge and revalidate the exact-input runs.

## Verification

Synthetic contract tests cover invalid status, no frame, bad/unaligned
output, timestamp overflow and a successful write. The Windows hybrid build
and exact-ISO run verify that the original movie state is linked once and
the new NID reads live decoded timestamps while AOT and interpreter execution
continue. Android compilation and device execution must be reported
separately; this decision alone proves neither title boot nor gameplay.

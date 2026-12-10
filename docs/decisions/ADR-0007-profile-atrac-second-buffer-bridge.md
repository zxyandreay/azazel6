# ADR-0007: Bind the ATRAC second-buffer query to shared decoder state

**Status:** Accepted for bounded hybrid research. **Date:** 2026-12-10.

## Context and decision

After the opening movie and a checked virtual-timer call, the exact-ISO
hybrid stopped at `sceAtracIsSecondBufferNeeded` (`0xECA32A99`). Pinned
PortableKit already owns ATRAC decoder IDs, streaming state and the related
`sceAtracGetSecondBufferInfo` contract in `host/hle/hle_atrac.cpp`. That
contract reports that its stored streamed-loop data requires no second
buffer. Its private context table is unavailable through the normal profile
hook. Returning zero without checking the live ID would hide invalid or
unloaded decoder state.

Compile the unmodified pinned ATRAC translation unit once inside a profile
bridge, replacing its source entry in only the Tekken game target. Bind the
missing NID only when the decoder is available. A loaded ID returns zero
because the pinned decoder does not request a second buffer; an absent or
unloaded in-pool ID returns its existing no-data error, and an out-of-pool ID
returns its existing bad-ID error. The bridge creates no second decoder or
independent ID pool. The CMake source-count guard fails if the pinned layout
changes.

## Consequences and verification

This seam depends on private C++ names, so the external revision and clean
checkout checks remain essential. A later generic PortableKit API should
replace the bridge. Synthetic tests cover loaded, absent and boundary IDs.
The exact-ISO Windows run observed loaded ID 0, returned zero, continued to
its 2,000,000-dispatch limit and captured a later 3D `GAME OVER` scene.
Android ARM64 compilation and signed APK packaging are separate evidence;
the newly packaged APK has not been device tested. No audio output or
playable combat is claimed.

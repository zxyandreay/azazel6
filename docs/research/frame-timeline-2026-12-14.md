# Bounded Windows hybrid frame timeline

**VERIFIED, 2026-12-14.** A strict exact-ISO Windows Vulkan hybrid ran to its
4,000,000-dispatch bound. The existing pinned PortableKit frame-capture hook
sampled the game target every 600 presented frames; the Azazel6 runner enabled
the hook only for this bounded rendered action and summarized each BMP. The
exact ISO SHA-256 was
`45e9eaa105afda7c44204909e7fa22321236c89158bd7d26b52aba2f2e0794c8`.
The run recorded one native Tekken entry call, 72 native hot-function calls and
2,765,723,708 interpreted instructions. It returned the expected research
boundary status with no missing strict HLE import.

Frames 600 through 5,400 were black at the 600-frame samples. Frames 6,000
and 6,600 had 522,240 nonblack pixels each; visual inspection of frame 6,000
showed two fighters in a 3D scene under `GAME OVER`. Every sampled game target
from frame 7,200 through 10,800 was black. The final bounded capture was also
black. These samples locate visible-to-black output between frames 6,600 and
7,200; they do not prove every intervening frame was black or identify the
cause. The guest continued to 374,684 ms virtual time. Its HLE histogram
counted 11,240 `sceDisplaySetFrameBuf` calls and 37,473
`sceDisplayWaitVblankStartCB` calls, so the sampled black output does not mean
the entire guest stopped.

Subsequent input tests showed the `GAME OVER` imagery can occur in the idle
launch sequence; it is not evidence of interactive combat. The game also
displayed a `PRESS START BUTTON` prompt after guest Start input. See
[title-input evidence](title-input-2026-12-15.md).

The report, log and BMPs remain ignored under
`local/portablekit-frame-timeline-2026-12-14/`. This is Windows hybrid game
evidence, not Android rendering or title-screen proof. The next graphics
experiment should correlate guest display/GE and movie state around the
6,600–7,200 frame interval without changing the shared HLE return behavior.

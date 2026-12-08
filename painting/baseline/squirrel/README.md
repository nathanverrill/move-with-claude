# Baseline: the squirrel

The regression case for painting v2. It is the v1 painting (tag `v1-poc`) exactly as it was, with nothing changed:

> "Paint and share a Squirrel in a tree in the style of Monet"

![The v1 render: a red squirrel on a branch of an autumn tree in broken touches of colour](v1-render.jpg)

| File | What it is |
|---|---|
| `generate.py` | The generator that wrote the painting, the input to v2. It is seeded, so it writes the same plans every time. |
| `touches.py` | The helpers it imports, copied from v1 (`painter/generate.py`) so it runs on its own. |
| `plans/p1`-`p6` | The six passes in v1's stroke-plan format: 4,560 strokes. `p5`, the squirrel, was written by hand (restored from v1's canvas state); `p5-first-try` is the generator's undone first squirrel, not part of the painting. |
| `squirrel.pal.json` | The same painting in PAL (step 1): written by `tools/pal/v1_to_pal.py`, checked with `docker compose run --rm pal-check baseline/squirrel/squirrel.pal.json`, and matching v1's own canvas state stroke for stroke. |
| `v1-render.png` | v1's canvas as Claude saw it with `look`: 1500 x 1125 px for 600 x 450 mm. |
| `v1-render.jpg` | The same, as shown in the READMEs. |

To check it: `python3 generate.py` rewrites `plans/` and `git diff` shows nothing.

## History: the p5 discrepancy

The squirrel pass in the v1 archive (tag `v1-poc`, `paintings/2026-12-08-squirrel-after-monet/plans/p5`) is **not** the squirrel v1 painted. It holds the generator's first-try squirrel (14 strokes, a 9 mm brush), which was undone during painting. The pass v1 actually painted, and which `v1-render.png` shows, was written by hand: 18 strokes, starting with a 22 mm tail plume.

The hand-written pass was lost when the painting was first committed, because the generator, run afterwards, overwrote `p5`. Nobody noticed, because the render was correct and the plan file looked plausible.

v2's step 1 found it. Converting the baseline to PAL and comparing it stroke by stroke with v1's own saved canvas state gave 4,556 strokes, not 4,560. The difference was all in `p5`. The hand-written pass was restored from that canvas state, and all 4,560 strokes now match exactly. The tag is left as it was, as the historical record.

This is what a deterministic contract check adds over looking at a picture: it found an error that visual inspection had not.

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
| `v2-preview.png` | The same painting rendered from `squirrel.pal.json` by the preview stage (step 2, Cairo). |
| `v1-v2-side-by-side.jpg` | v1's render (left) beside v2's preview (right). |
| `v1-render.png` | v1's canvas as Claude saw it with `look`: 1500 x 1125 px for 600 x 450 mm. |
| `v1-render.jpg` | The same, as shown in the READMEs. |

To check it: `python3 generate.py` rewrites `plans/` and `git diff` shows nothing.

## History: the p5 discrepancy

The squirrel pass in the v1 archive (tag `v1-poc`, `paintings/2026-12-08-squirrel-after-monet/plans/p5`) is **not** the squirrel v1 painted. It holds the generator's first-try squirrel (14 strokes, a 9 mm brush), which was undone during painting. The pass v1 actually painted, and which `v1-render.png` shows, was written by hand: 18 strokes, starting with a 22 mm tail plume.

The hand-written pass was lost when the painting was first committed, because the generator, run afterwards, overwrote `p5`. Nobody noticed, because the render was correct and the plan file looked plausible.

v2's step 1 found it. Converting the baseline to PAL and comparing it stroke by stroke with v1's own saved canvas state gave 4,556 strokes, not 4,560. The difference was all in `p5`. The hand-written pass was restored from that canvas state, and all 4,560 strokes now match exactly. The tag is left as it was, as the historical record.

This is what a deterministic contract check adds over looking at a picture: it found an error that visual inspection had not.

## v1 and v2 compared (step 2)

![v1's render on the left, v2's Cairo preview on the right](v1-v2-side-by-side.jpg)

**The contract is equivalent.** The preview draws all 4,560 strokes in order, each with its own paint, opacity, brush width and brush end, as its test checks stroke by stroke.

**The look is not identical, because the renderers differ.** The mean difference per pixel is 22 of 255 at full size, and 14.5 at 40 x 30 pixels, the painting seen from across a room. Composition, colour layout and every element are in place. What Cairo does not do that v1's hand-written brush did:

- **Bristles.** v1 drew each stroke as many semi-transparent bristles with varied shade; Cairo draws one solid line. The same touches therefore cover more: the foliage is denser and the average colour warmer (157, 148, 128 against 145, 144, 134).
- **Taper, paint load and ragged ends.** v1's round strokes tapered, faded along their length and ended unevenly; Cairo's are even.
- **Soft fills.** v1 laid a fill as wavy rows of strokes; Cairo fills the rectangle, so the bands of sky, water and meadow have hard edges.
- **Dabs.** v1's renderer turned each dab at a random angle. Direction is an artistic choice, so PAL 1.1 gives dabs an optional `angle`; the squirrel's two dabs have none, so they are horizontal.
- **Dry brush** is shown as a dashed line, an approximation.

None of this changes what the painting is. If a more painterly preview matters for judging work, MyPaint's brush engine is the candidate to evaluate.

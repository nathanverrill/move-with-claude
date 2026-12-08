# Baseline: the squirrel

The regression case for painting v2. It is the v1 painting (tag `v1-poc`) exactly as it was, with nothing changed:

> "Paint and share a Squirrel in a tree in the style of Monet"

![The v1 render: a red squirrel on a branch of an autumn tree in broken touches of colour](v1-render.jpg)

| File | What it is |
|---|---|
| `generate.py` | The generator that wrote the painting, the input to v2. It is seeded, so it writes the same plans every time. |
| `touches.py` | The helpers it imports, copied from v1 (`painter/generate.py`) so it runs on its own. |
| `plans/p1`-`p6` | The six passes in v1's stroke-plan format: 4,560 strokes. `p5`, the squirrel, was written by hand (restored from v1's canvas state); `p5-first-try` is the generator's undone first squirrel, not part of the painting. |
| `squirrel.pal.json` | The same painting in PAL (step 1): written by `tools/pal/v1_to_pal.py`, checked with `docker compose run --rm schema-check --schemafile contracts/pal/pal-1.schema.json baseline/squirrel/squirrel.pal.json`, and matching v1's own canvas state stroke for stroke. |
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

**The look is close, not identical, because the renderers differ.** Two changes (Tier 1) brought it from a mean difference per pixel of 22.1 to **14.8** of 255 at full size, and from 14.5 to **7.5** at 40 x 30 pixels, the painting seen from across a room. The mean colour is now 146, 143, 129 against v1's 145, 144, 134. The two changes:

- **Fills: a v1 compatibility rule in the converter.** v1 painted a wash as rows of strokes about half a brush apart, so every point got about two coats of its opacity. PAL's opacity is the coverage the finished mark should achieve, so the converter writes a v1 wash at opacity a as a fill at 1 - (1 - a)^2. This rule assumes two uniform coats, as v1's renderer laid them. It is not a model of real paint, pigment or brush pressure, and lives only in `tools/pal/v1_to_pal.py`.
- **Square stroke ends: a choice of the Cairo renderer,** closer to v1's tapered strokes than round ends. PAL says nothing about stroke ends.

What remains is brushwork that v1's hand-written brush had and Cairo does not:

- **Bristles:** v1 drew each stroke as many semi-transparent bristles with varied shade; Cairo draws one solid line.
- **Taper, paint load and ragged ends:** v1's strokes narrowed, faded along their length and ended unevenly.
- **Soft fills:** v1's fills had wavy, streaky rows; Cairo's are flat rectangles with hard edges.
- **Dry brush:** shown as a dashed line. With square ends it now looks mechanical, like the marks on a ruler (the trunk's lit side, the branch, the tail's rim).
- **Dabs:** v1's renderer turned each dab at a random angle. Direction is an artistic choice, so PAL 1.1 gives dabs an optional `angle`; the squirrel's two dabs have none, so they are horizontal.

None of this changes what the painting is. v1 is not ground truth either: it was an earlier software approximation of paint. Once a robot paints, what it actually puts on the canvas becomes the reference. If a more painterly preview matters for judging work, MyPaint's brush engine is the candidate to evaluate.

## On the Panda (step 4)

`squirrel.toolpath.json` (from the planner, not committed) is followed by a physics-simulated Franka Panda in MuJoCo, which writes `panda.execution.json` and a Rerun recording, `panda.rrd`.

**The first 2 minutes** of the toolpath:
- every stroke touched the canvas (24 of 24), with 100% of planned contact;
- the brush tip followed the plan to **1.5 mm** mean error;
- every dip reached its paint (7 of 7);
- 16 failures were reported, nearly all brief transients over 5 mm as the brush touches down.

Getting there was measured step by step, while touching:

| Change to the adapter's controller | Error while touching (median) |
|---|---|
| None | 15.7 mm |
| Velocity feedforward, then gravity compensation | 0.6 mm |
| The brush's roll about its own axis freed | fixes a long fill row stuck against the last joint's limit |

**The whole painting** (85 minutes of arm time) drifts after its clean start: 3,846 of 4,583 strokes touched, 44 of 66 dips reached, 37 mm mean error. This is the open problem of step 4.

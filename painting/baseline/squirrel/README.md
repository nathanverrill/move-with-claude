# Baseline: the squirrel

The regression case for painting v2. It is the v1 painting (tag `v1-poc`) exactly as it was, with nothing changed:

> "Paint and share a Squirrel in a tree in the style of Monet"

![The v1 render: a red squirrel on a branch of an autumn tree in broken touches of colour](v1-render.jpg)

| File | What it is |
|---|---|
| `generate.py` | The generator that wrote the painting, the input to v2. It is seeded, so it writes the same plans every time. |
| `touches.py` | The helpers it imports, copied from v1 (`painter/generate.py`) so it runs on its own. |
| `plans/p1`-`p6` | The six passes in v1's stroke-plan format: 4,560 strokes. `p5`, the squirrel, was written by hand (restored from v1's canvas state); `p5-first-try` is the generator's undone first squirrel, not part of the painting. |
| `squirrel.pal.json` | The same painting in PAL (step 1): written by `tools/pal/v1_to_pal.py`, checked with `docker compose run --rm schema-check --schemafile contracts/pal/pal.schema.json baseline/squirrel/squirrel.pal.json`, and matching v1's own canvas state stroke for stroke. |
| `v2-preview.png` | The same painting rendered from `squirrel.pal.json` by the preview stage (step 2, MyPaint's brushes). |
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

![v1's render on the left, v2's preview painted with MyPaint's brushes on the right](v1-v2-side-by-side.jpg)

**The contract is equivalent.** The preview paints all 4,560 strokes in order, each with its own paint, opacity, brush and handling, as its test checks.

**The look differs because the brushes differ.** The preview paints with libmypaint, MyPaint's brush engine: real round, flat, rigger and bristle brushes with pressure, tapered ends, bristle texture and wet paint that mixes. v1 drew each stroke as many thin, semi-transparent bristles. As a sanity check that the same painting came through intact, `compare.py` measures the mean difference per pixel from v1's render: 16.6 of 255 at full size and 9.7 at 40 x 30 pixels, the painting seen from across a room. It is not a score: v1's render is not the truth, only an earlier software guess at paint, so the number only says nothing went missing or came out the wrong colour. (The earlier Cairo preview measured closer, 14.8, with square stroke ends that looked less like paint.)

- **Fills: a v1 compatibility rule in the converter.** v1 painted a wash as rows of strokes about half a brush apart, so every point got about two coats of its opacity. PAL's opacity is the coverage the finished mark should achieve, so the converter writes a v1 wash at opacity a as a fill at 1 - (1 - a)^2. This rule assumes two uniform coats, as v1's renderer laid them. It is not a model of real paint, pigment or brush pressure, and lives only in `tools/pal/v1_to_pal.py`. The preview lays a fill in rows, about two coats, each reaching half of it.
- **The squirrel predates brush handling in PAL,** so its brushes have no bristle and its strokes no pressure, start or end: each is painted with the defaults (a soft brush, medium pressure, a touch start and a lift).
- **Marks are fuller and bolder** than v1's see-through bristles, and the preview has no canvas texture yet, so a dry stroke cannot skip over the grain as real dry brush does.

None of this changes what the painting is. v1 is not ground truth either: it was an earlier software approximation of paint. Once a robot paints, what it actually puts on the canvas becomes the reference. 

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

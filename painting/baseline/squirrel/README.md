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

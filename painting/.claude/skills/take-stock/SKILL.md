---
name: take-stock
description: Step back and take stock of the whole painting the way a painter does - tilting the head, squinting, a mirror, looking away and back - changing how it is seen, not the painting. Use when an intention in the painting is complete, before deciding the next one.
---

# Take stock

A painter doesn't change the painting to see it differently; they change how they look at it.
You wrote the brief and every stroke, so you see what you meant, not what is there. Step back
when an intention is complete (never in the middle of one), then decide: keep it, build on what
came out alive, or correct it.

1. **Render it with its views:** `docker compose run --rm painting python tools/paint.py <sketch.svg> <png> --views`
   writes the painting and, beside it, `.tilt` (turned 15 degrees), `.blur` (squinting), `.flip`
   (mirrored) and `.far` (small, as from across the room).
2. **Look yourself,** at the PNG and its views, as if someone else had painted it: shapes and values
   first, then what it is.
3. **Fresh eyes, when it matters** (after the masses, before you call it done): send one subagent per
   view, all at once, each with only that image's path and this, nothing else, never your brief:
   "Look at this painting (it is shown <turned / blurred / mirrored / small>). Note what seems off and
   what works, and where. One line overall." Add one asking: "Does this look like AI made it,
   generic and machine-made rather than painted by a hand? Yes or no, and why."
4. **Decide.** What most views agree on is real. What only a changed view saw is what you missed.
   The reviewers don't know what you meant; you do. Set aside any note that goes against your
   intent, saying why in a line. Fix the largest things first: masses and values before edges.

Also check how the painting is *described*, while writing it:
`docker compose run --rm painting python tools/too_exact.py <pal>` says where an intention is written
more like a machine than a hand (no freedom, one handling or brush size throughout, ruled or gridded
marks). Sometimes exact is meant; otherwise vary it.

---
name: take-stock
description: Pause and take stock of the whole painting the way a painter steps back, tilts their head, squints or checks it in a mirror - changing how it is seen, not the painting. Use when an intention in the painting is complete, before deciding the next one.
---

# Take stock

A painter doesn't change the painting to see it differently; they change how they look at it.
Tilting the head, squinting, stepping back, a mirror and looking away all interrupt the eye's habit
of seeing what it expects. Here the habit is worse: you wrote the brief and every stroke, so you see
what you meant, not what is there. Change the way you see before you decide what comes next:

    intention → paint it → it is complete → take stock → continue, build on it, or correct

## When: when an intention is complete

Create until an intention is fulfilled, then look before starting the next. The unit is the
intention, not time or strokes: a thousand strokes of leaves get one look, and ten strokes that set
the tree's silhouette get one too.

Write each pass of a painting as one intention:
- **`name`:** what it sets out to do: "trunk and limbs", "foliage in sun", "last light".
- **`check`** (optional): what completing it means, in words, for you to compare the stock with:
  "the trunk's shape, proportions and placement", "the canopy's density, silhouette and balance".

`tools/take-stock/when.py` pauses at the end of every pass. A pass the robot got wrong is a pause too.

**A pause is always between strokes, never during one.** Finish the stroke, lift the brush, then
look. A robot taking stock does the same: it completes the stroke in hand and lifts clear first.

## Ways of looking

Taking stock is every way of looking below, all at once, each at the whole painting. `take_stock.py`
reads this list: each line is a way of looking, the view it uses in brackets when that differs from
its name, then what its reviewer is told. Add or remove a way here; its picture is made in
`tools/take-stock/views.py`.

- fresh:
- tilt: It is shown turned 15 degrees.
- blur: It is shown blurred.
- flip: It is shown mirrored left to right.
- far: It is shown small, as if from across a room.
- slop (fresh): Decide whether it looks like AI made it: AI slop, generic and machine-made rather than painted by a hand. Begin your overall verdict with yes or no, then say why.

Each reviewer gets its one view and a two-line prompt, and nothing else: no brief, no PAL, no
history, no tools, and not each other's answers. All of them take about 20 s and $0.12 to $0.21 together (more for a busier painting).
- **One view per reviewer, never a sheet of views:** a sheet lets one view explain away another.
- **No intent, minimal steering:** a reviewer is told only how its view is shown, never what the
  painting is meant to be. Only the slop look is given a question, because judging that is its job.
- **Never pass your own critique in:** the reviewers are you looking away and back.

```sh
docker compose run --rm preview python3 tools/preview/render.py <painting.pal.json> out/stock/now.png
python3 tools/take-stock/take_stock.py out/stock/now.png out/stock/now.stock.json --pal <painting.pal.json>
```

With `--pal`, taking stock also reads how the painting is described, not only how it looks
(`tools/take-stock/too_exact.py`, plain code). It says where an intention is written more like a
machine than a hand: no freedom, one handling for every stroke, one brush size or opacity throughout,
marks all the same length or turned the same way, strokes ruled straight or level, marks on whole
millimetres or evenly spaced. Sometimes exact is meant (a crisp edge, a level horizon); otherwise
vary it: freedom, pressure, start and end, several brush sizes, curves.

## Reading the stock, and what to do next

Each reviewer's notes are mapped back onto the painting and grouped by place:
- **seen in most views:** the strongest findings;
- **discoveries,** seen only in a changed view: what the plain look missed;
- **strengths:** what to protect;
- **the slop verdict:** whether it looks AI-made, and why. Treat a yes like any other note: the
  painting reads as generic or mechanical somewhere, and the notes say where.

Then compare them with your intention and its check. The pause is not only for corrections: it is
where the painting can change your mind.
- **Not what you meant, and worse:** correct it in the next pass, largest things first (masses and
  values before edges and details).
- **Not what you meant, but alive** (an edge that came out better than planned, a colour that
  sings): keep it, and let the next intention build on it.
- **What you meant:** go on to the next intention.

The stock is advice, not orders. The reviewers don't know what you meant, and you do: you may set
any note aside, all of them if you choose, when it goes against your true intent. Say why in a
line, so the choice is yours and not an oversight.

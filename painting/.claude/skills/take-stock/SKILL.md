---
name: take-stock
description: Pause and take stock of a painting the way a painter steps back, tilts their head, squints or checks it in a mirror - by changing how it is seen, not the painting. Use between passes when painting, to decide when to pause and to read what the reviewers saw before revising.
---

# Take stock

A painter doesn't change the painting to see it differently; they change how they look at it.
Tilting the head, squinting, stepping back, a mirror and looking away all interrupt the eye's
habit of seeing what it expects. Here the habit is worse: you wrote the brief and every stroke, so
you see what you meant, not what is there. Change the way you see before you decide what to fix:

    paint a pass → when it is worth it, take stock → compare with the intent → revise in PAL

## When to take stock

Pause when looking again is worth more than painting on, not at fixed intervals.
`tools/take-stock/when.py` scores each point in the painting from what it can observe:
- **a pass finished** (a milestone);
- **brushes about to get much smaller** (broad to fine: check the whole first);
- **strokes changing the picture less and less** (diminishing returns, the risk of overworking);
- **the robot not doing what was planned** (from an execution result);
- **how much has changed since the last look**.

It pauses when the value of looking passes the cost. Its weights are guesses still to be tested.

When you paint pass by pass yourself:
- take stock at least at the end of the block-in, before the details, and before you call it done;
- add a pause whenever you are unsure what the next stroke should be, or the preview surprised you.

## How

```sh
docker compose run --rm preview python3 tools/preview/render.py <painting.pal.json> out/stock/now.png
python3 tools/take-stock/take_stock.py out/stock/now.png out/stock/now.stock.json
```

`take_stock.py` takes the current painting in and, for each way of looking, transforms it then and
there (nothing pre-made, nothing written to disk) and shows that one view to its own reviewer:
- **fresh:** as it is;
- **tilt:** turned 15°;
- **blur:** squinting;
- **flip:** mirrored;
- **far:** shrunk, as from across the room.

All five run at once. Each reviewer gets one view and a two-line prompt, and nothing else: no
brief, no PAL, no history, no tools, and not each other's answers. It takes about 20 s and costs
about $0.12. The rules that make it work:
- **One view per reviewer, never a sheet of views.** A sheet lets one view explain away another.
- **No intent, minimal steering.** The reviewer is told only how the view is shown (turned, blurred,
  mirrored, small), never what the painting is meant to be or what to look for.
- **Never pass your own critique in.** The reviewers stand for "looking away and back".

## Reading the stock

The result has each view's notes, mapped back onto the painting (x, y as shares of it), and the
notes grouped by place:
- **Seen in most views:** the strongest findings. Every way of looking agrees.
- **Discoveries:** seen only in a changed view, not in the fresh one. They are what the plain look
  missed; the blurred view finds composition and value problems, the mirrored one balance, the
  tilted one geometry.
- **Strengths:** what to protect when revising.

Then compare with the intent, which only you know:
- **Intended** (the reviewer doesn't know the brief): keep it, but ask whether it reads as meant.
- **A mistake:** fix it in a new pass. Fix the largest first: masses and values before edges and
  details.
- **Not intended, but better:** consider taking it.

Write the correcting pass, render it, and take stock again only if the change was large.

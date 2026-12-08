"""Realize: an intention, with its freedom, becomes one painting. PAL in, PAL out.

    docker compose run --rm planner python tools/realize/realize.py <in.pal.json> <out.pal.json> [--seed N]

A painter doesn't put a stroke at an exact point; they put it somewhere around there, a little
heavier or lighter, a little longer or shorter, and the intention stays recognisable. A pass says how
much freedom it has, in a word (PAL 1.3, `freedom`):
- tight: a highlight in an eye; almost exactly as written
- some:  most painting
- loose: a broad, expressive patch of foliage
A pass without one is painted exactly as written.

Each stroke is realized within its pass's FREEDOM: where it starts and where it ends (each within
`place` mm, so a long stroke wanders no more than a short one), a dab's turn (degrees) and its
opacity (a share). Values nearer the intention are more likely (a normal spread, cut off at the
limit). A stroke's path drifts smoothly from its start to its end, rather than jittering point by
point, as a hand does. The same seed gives the same painting; another seed, another
realization of the same intention. The numbers are a first guess, to be judged by eye.

Physics and safety are not loosened here: the planner and the robot still keep every limit.
"""

import argparse
import json
import random

FREEDOM = {   # place mm, turn degrees, opacity share
    "tight": {"place": 0.5, "turn": 3, "opacity": 0.03},
    "some": {"place": 3.0, "turn": 10, "opacity": 0.08},
    "loose": {"place": 8.0, "turn": 25, "opacity": 0.15},
}


def around(rng, limit):
    """Somewhere within ±limit, more likely near 0."""
    return max(-limit, min(limit, rng.gauss(0, limit / 2)))


def realize_stroke(s, f, rng):
    s = dict(s)
    s["opacity"] = round(min(1.0, max(0.05, s.get("opacity", 1) * (1 + around(rng, f["opacity"])))), 3)
    if s["type"] == "stroke":
        path, n = s["path"], len(s["path"]) - 1           # start and end each move a little; between, a drift
        a, b = [around(rng, f["place"]) for _ in range(2)], [around(rng, f["place"]) for _ in range(2)]
        s["path"] = [[round(x + a[0] + (b[0] - a[0]) * i / n, 2), round(y + a[1] + (b[1] - a[1]) * i / n, 2)]
                     for i, (x, y) in enumerate(path)]
    elif s["type"] == "dab":
        s["at"] = [round(v + around(rng, f["place"]), 2) for v in s["at"]]
        s["angle"] = round((s.get("angle", 0) + around(rng, f["turn"])) % 360, 1)
    else:                                                    # a fill: its edges move a little
        a = s["area"]
        dx, dy, dw, dh = (around(rng, f["place"]) for _ in range(4))
        s["area"] = {"x": round(a["x"] + dx, 2), "y": round(a["y"] + dy, 2),
                     "width": round(max(1.0, a["width"] + dw), 2), "height": round(max(1.0, a["height"] + dh), 2)}
    return s


def realize(doc, seed=0):
    rng = random.Random(seed)
    out = dict(doc)
    out["passes"] = []
    for p in doc["passes"]:
        f = FREEDOM.get(p.get("freedom"))
        p = {k: v for k, v in p.items() if k != "freedom"}
        if f:
            p["strokes"] = [realize_stroke(s, f, rng) for s in p["strokes"]]
        out["passes"].append(p)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pal")
    ap.add_argument("out")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    doc = json.load(open(a.pal))
    free = {p.get("freedom", "exact") for p in doc["passes"]}
    with open(a.out, "w") as f:
        json.dump(realize(doc, a.seed), f, separators=(",", ":"))
    print(f"realized {sum(len(p['strokes']) for p in doc['passes'])} strokes (seed {a.seed}; "
          f"freedom: {', '.join(sorted(free))}): {a.out}")

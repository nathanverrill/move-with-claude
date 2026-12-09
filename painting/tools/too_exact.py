"""Too exact? Read a painting's PAL and say, in a painter's words, where it is described more like a
machine than a hand: the signs that make a painting look generated. Use it while writing, on each
intention before it is painted; taking stock is about the image, this is about the description. It
reads the intention (PAL before realize), changes nothing, and is advice.

    docker compose run --rm painting python tools/too_exact.py <painting.pal.json>

Per pass (one intention), with at least MANY marks:
- no freedom: painted exactly as written (PAL's `freedom`)
- one handling: every stroke with the same pressure, start and end
- stamped: one brush size throughout, marks nearly all the same length, dabs all turned the same
  way, or one opacity throughout
- ruled: strokes dead straight, or exactly level or upright
- gridded: marks placed on round numbers, or evenly spaced

"Nearly the same" is variation under SAME (a share of the mean): a guess, to be judged by eye. A
pass may mean to be exact (a crisp edge, a ruled horizon): the painter decides.
"""

import json
import math
import statistics
import sys

from sketch import load

MANY, SAME, MOST = 20, 0.12, 0.8               # marks to judge a pass; variation that reads as stamped; share


def spread(values):
    """How much values vary, as a share of their mean (0: all the same)."""
    m = statistics.fmean(values)
    return statistics.pstdev(values) / abs(m) if m else 0.0


def length(path):
    return sum(math.dist(a, b) for a, b in zip(path, path[1:]))


def straight(path):
    """True if every point lies on the line from the first to the last (within 0.2 mm)."""
    (x0, y0), (x1, y1) = path[0], path[-1]
    d = math.dist(path[0], path[-1]) or 1
    return all(abs((x1 - x0) * (y0 - y) - (x0 - x) * (y1 - y0)) / d < 0.2 for x, y in path)


def where(s):
    return s["path"][0] if s["type"] == "stroke" else s["at"] if s["type"] == "dab" else [s["area"]["x"], s["area"]["y"]]


def check_pass(p):
    marks = [s for s in p["strokes"] if s["type"] != "fill"]
    if len(marks) < MANY:
        return []
    found = []
    if not p.get("freedom"):
        found.append("no freedom: every mark is painted exactly where it is written")
    handling = {(s.get("pressure", "medium"), s.get("start", "touch"), s.get("end", "lift")) for s in marks}
    if len(handling) == 1:
        found.append(f"one handling: all {len(marks)} marks pressed, started and ended the same way")
    strokes = [s for s in marks if s["type"] == "stroke"]
    dabs = [s for s in marks if s["type"] == "dab"]
    if len(strokes) >= MANY and spread([length(s["path"]) for s in strokes]) < SAME:
        found.append(f"stamped: {len(strokes)} strokes nearly all the same length")
    if len(dabs) >= MANY and len({round(s.get("angle", 0)) for s in dabs}) <= 2:
        found.append(f"stamped: {len(dabs)} dabs all turned the same way")
    if len({s["brush"] for s in marks}) == 1:
        found.append(f"stamped: one brush size for all {len(marks)} marks")
    if len({s.get("opacity", 1) for s in marks}) == 1:
        found.append(f"stamped: one opacity for all {len(marks)} marks")
    if len(strokes) >= MANY:
        ruled = sum(straight(s["path"]) for s in strokes)
        if ruled >= MOST * len(strokes):
            found.append(f"ruled: {ruled} of {len(strokes)} strokes dead straight")
        level = sum(s["path"][0][0] == s["path"][-1][0] or s["path"][0][1] == s["path"][-1][1] for s in strokes)
        if level >= MOST * len(strokes):
            found.append(f"ruled: {level} of {len(strokes)} strokes exactly level or upright")
    pts = [where(s) for s in marks]
    if sum(float(x).is_integer() and float(y).is_integer() for x, y in pts) >= MOST * len(pts):
        found.append("gridded: marks placed on whole millimetres")
    gaps = [min(math.dist(a, b) for j, b in enumerate(pts) if j != i) for i, a in enumerate(pts[:400])]
    if spread(gaps) < SAME:
        found.append("gridded: marks evenly spaced")
    return found


def too_exact(doc):
    """{pass id: [what reads as too exact]} for the passes where something does."""
    return {p["id"]: f for p in doc["passes"] if (f := check_pass(p))}


if __name__ == "__main__":
    doc = load(sys.argv[1])
    found = too_exact(doc)
    names = {p["id"]: p.get("name", "") for p in doc["passes"]}
    for pid, notes in found.items():
        print(f"  {pid} {names[pid]}:")
        for n in notes:
            print(f"    - {n}")
    print(f"{len(found)} of {len(doc['passes'])} intentions read as too exact somewhere. {sys.argv[1]}")

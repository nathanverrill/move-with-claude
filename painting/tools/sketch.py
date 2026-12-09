"""A painter's sketch, in SVG, becomes PAL: Claude decides the painting (shapes, colours, how each is
painted); this expands it into strokes. paint.py and robot.py read a .svg directly through it.

    docker compose run --rm painting python tools/sketch.py <sketch.svg> <out.pal.json> [--seed 1]

The sketch: an SVG whose viewBox is the canvas in millimetres (origin top-left, y down), with
`data-ground` the canvas colour. Each top-level <g> is one intention (a PAL pass): `id`, `data-name`
(what it sets out to do), `data-check`, `data-freedom` (tight, some, loose). Each shape inside (rect,
circle, ellipse, polygon, path, line) is painted with its `fill` (or `stroke` for a line), and says how,
on itself or its group:
- `data-touch`: wash (overlapping rows across the shape), strokes (short broken strokes inside it),
  dabs (touches inside it), or line (one stroke along the shape's own path; the default for a
  shape with no fill)
- `data-brush`: "<shape> <size mm> [soft|stiff]", e.g. "flat 40 stiff"
- `data-angle` (degrees, 0 along x, 90 down), `data-length` (mm, for strokes), `data-colors` (a few
  colours to vary the marks with: broken colour)
- `data-edge`: crisp, soft (the default) or lost: how far its marks spill past the shape
- `data-density`: full (the default), some or sparse: how closely its marks cover it (a wash stays
  continuous and is thinner instead)
- `data-pressure`, `data-start`, `data-end`, `data-technique`, and `opacity`, as in PAL
Marks are applied as a hand would: varied in length, pressure and direction (which drifts across the
canvas), a little off the straight line, washes as broken overlapping sweeps, thin unless told otherwise.
A seeded random keeps it repeatable: the same sketch gives the same painting.
"""

import argparse
import json
import math
import random

import svgelements as se
from shapely.geometry import LineString, Point, Polygon

HANDLING = ("pressure", "start", "end", "technique")


def attr(e, name, default=None):
    return e.values.get(f"data-{name}", default)


def points(shape, step=4.0):
    """The shape's outline (or path) as points about every `step` mm."""
    path = se.Path(shape)
    n = max(2, math.ceil(path.length(error=1e-3) / step))
    return [(p.x, p.y) for p in (path.point(i / (n - 1)) for i in range(n))]


def grid(area, spacing, rng):
    """Points inside the area on a jittered grid, `spacing` apart."""
    x0, y0, x1, y1 = area.bounds
    out, y = [], y0 + spacing / 2
    while y < y1:
        x = x0 + spacing / 2
        while x < x1:
            p = (x + rng.uniform(-.4, .4) * spacing, y + rng.uniform(-.4, .4) * spacing)
            if area.contains(Point(p)):
                out.append(p)
            x += spacing
        y += spacing
    return out


EDGE = {"crisp": 0.0, "soft": 0.5, "lost": 1.5}     # how far marks may spill past their shape, in brush widths
DENSITY = {"full": 1.0, "some": 1.8, "sparse": 3.0}  # how far apart its marks are, as a multiple of full cover


def drift(x, y):
    """How the hand's direction wanders across the canvas, in degrees: slowly, never a fixed angle."""
    return 25 * math.sin(x / 90 + y / 140) + 15 * math.sin(y / 60 - x / 170)


def wobble(x0, y0, x1, y1, amount, rng):
    """A stroke from one point to another, as a hand draws it: a little off the straight line."""
    n = max(2, int(math.dist((x0, y0), (x1, y1)) / 40) + 1)
    nx, ny = -(y1 - y0), x1 - x0
    norm = math.hypot(nx, ny) or 1
    pts = []
    for i in range(n + 1):
        t, off = i / n, (rng.uniform(-amount, amount) if 0 < i < n else 0)
        pts.append([round(x0 + (x1 - x0) * t + nx / norm * off, 1), round(y0 + (y1 - y0) * t + ny / norm * off, 1)])
    return pts


def marks(e, area, touch, size, angle, rng):
    """How a hand paints this shape: marks of varied length, pressure and direction, spilling a little
    past the shape (data-edge), as (type, path or point, angle, handling)."""
    if touch == "line":
        pts = points(e, step=max(5.0, size))
        return [("stroke", [[round(x, 1), round(y, 1)] for x, y in pts], None, {})]
    area = area.buffer(size * EDGE.get(attr(e, "edge", "soft"), 0.5))
    apart = DENSITY.get(attr(e, "density", "full"), 1.0)
    hand = lambda: {} if attr(e, "pressure") else {"pressure": rng.choices(["light", "medium", "heavy"], [3, 5, 2])[0]}
    out = []
    if touch == "wash":                              # broken, overlapping sweeps across the shape
        cx, cy = area.centroid.x, area.centroid.y
        reach = math.dist(area.bounds[:2], area.bounds[2:]) / 2 + size
        k = -reach
        while k < reach:
            a = math.radians(angle + rng.uniform(-6, 6))
            d = (math.cos(a), math.sin(a))
            ox, oy = cx - d[1] * k, cy + d[0] * k
            t = -reach
            while t < reach:                         # segments of varied length, overlapping a little
                seg = rng.uniform(4, 10) * size
                row = LineString([(ox + d[0] * t, oy + d[1] * t), (ox + d[0] * (t + seg), oy + d[1] * (t + seg))])
                for part in getattr(row.intersection(area), "geoms", [row.intersection(area)]):
                    if part.length > size:
                        (x0, y0), (x1, y1) = part.coords[0], part.coords[-1]
                        out.append(("stroke", wobble(x0, y0, x1, y1, size * 0.2, rng), None, hand()))
                t += seg * rng.uniform(0.7, 0.95)
            k += size * rng.uniform(0.35, 0.6)
        return out
    length = float(attr(e, "length", size * 3))
    for x, y in grid(area, size * (0.8 if touch == "dabs" else 0.9) * apart, rng):
        t = math.radians(angle + drift(x, y) + rng.uniform(-20, 20))
        if touch == "dabs":
            out.append(("dab", [round(x, 1), round(y, 1)], round(math.degrees(t), 1), hand()))
        else:
            half = length * min(2.2, max(0.25, rng.lognormvariate(0, 0.5))) / 2   # mostly short, a few long
            dx, dy = math.cos(t) * half, math.sin(t) * half
            out.append(("stroke", wobble(x - dx, y - dy, x + dx, y + dy, half * 0.25, rng), None, hand()))
    return out


def to_pal(svg_file, seed=1):
    svg = se.SVG.parse(svg_file, reify=True)
    rng = random.Random(seed)
    doc = {"title": svg.values.get("data-title", ""),
           "canvas": {"width": svg.viewbox.width, "height": svg.viewbox.height, "ground": attr(svg, "ground", "#f2e5c5")},
           "paints": {}, "brushes": {}, "passes": []}
    for i, g in enumerate(e for e in svg if isinstance(e, se.Group)):
        p = {"id": g.values.get("id") or f"p{i + 1}", "name": attr(g, "name", ""),
             **{k: attr(g, k) for k in ("check", "freedom") if attr(g, k)}, "strokes": []}
        for e in g.select(lambda e: isinstance(e, se.Shape)):
            shape, size, *bristle = attr(e, "brush", "round 10").split()
            brush = "-".join([shape, size, *bristle])
            doc["brushes"][brush] = {"shape": shape, "size": float(size), **({"bristle": bristle[0]} if bristle else {})}
            filled = e.fill is not None and e.fill.value is not None and not isinstance(e, (se.SimpleLine, se.Polyline))
            line = e.stroke if e.stroke is not None and e.stroke.value is not None else se.Color("black")
            colour = (e.fill if filled else line).hexrgb
            colours = (attr(e, "colors") or colour).split()
            touch = attr(e, "touch", "wash" if filled else "line")
            area = Polygon(points(e)).buffer(0) if touch != "line" else None
            if area is not None and area.is_empty:
                continue
            extra = {k: attr(e, k) for k in HANDLING if attr(e, k)}
            if e.values.get("opacity"):
                extra["opacity"] = float(e.values["opacity"])
            if touch == "wash" and "opacity" not in extra:   # washes thin, so what's under them shows; a sparse
                extra["opacity"] = round(0.7 / DENSITY.get(attr(e, "density", "full"), 1.0) ** 0.5, 2)  # wash, thinner
            for kind, where, turn, handling in marks(e, area, touch, float(size), float(attr(e, "angle", 0)), rng):
                c = rng.choice(colours)
                doc["paints"].setdefault(c, {"color": c.lower()})
                s = {"id": f"{p['id']}.{len(p['strokes']) + 1}", "type": kind, "paint": c, "brush": brush, **extra, **handling}
                s.update({"path": where} if kind == "stroke" else {"at": where, "angle": turn})
                p["strokes"].append(s)
        doc["passes"].append(p)
    return doc


def load(path, seed=1):
    """A painting from a PAL file, or from a sketch (.svg)."""
    return to_pal(path, seed) if str(path).endswith(".svg") else json.load(open(path))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("svg")
    ap.add_argument("pal")
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    doc = to_pal(a.svg, a.seed)
    json.dump(doc, open(a.pal, "w"))
    print(f"{sum(len(p['strokes']) for p in doc['passes'])} strokes in {len(doc['passes'])} passes: {a.pal}")

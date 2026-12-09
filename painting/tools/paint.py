"""PAL -> PNG, painted with real brushes, so Claude (or anyone) can look at a painting.

    docker compose run --rm painting python tools/paint.py <in.pal.json or sketch.svg> <out.png> [--views] [--seed 1]

With --views it also writes the painting seen other ways beside the PNG, for a fresh look (VIEWS:
turned, blurred like squinting, mirrored, small as from across the room). A pass with `freedom` is
realized first (realize.py), with the same seed as the robot uses, so both paint the same picture.

Every stroke is painted in order with libmypaint, MyPaint's brush engine, on a canvas primed with the
ground colour. The brush and how it is handled come from PAL, in a painter's terms:
- the brush's `shape` and `bristle` choose a brush from MyPaint's collection (BRUSHES); the technique
  can change how it is handled: a dry stroke is a light drag of a bristle brush (DRY) that breaks up
  over the surface, and a glaze is the same brush with paint thinned to a veil (GLAZE);
- its `size` is the width of its mark at medium pressure (each brush is calibrated once by painting
  a test stroke and measuring it); lighter pressure makes it thinner, heavier wider;
- a stroke's `pressure` (light, medium or heavy), how it `start`s (touch: land while moving, or
  press: press down first) and how it `end`s (lift, or taper: ease off while still moving) shape the
  pressure along it, and the brush answers with width, coverage and texture as it does under a hand;
- opacity is the coverage the mark should reach.
A fill is laid in rows with its brush, half a brush apart, back and forth; a dab is a short touch,
0.9 brush widths long, along its angle; a stroke follows a smooth curve through its points
(Catmull-Rom). Wet paint mixes with what is under it as the brushes do. It prints what it painted,
per pass and by type.
"""

import argparse
import functools
import json
import math
from collections import Counter

import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter

from mypaint import Canvas
from realize import realize
from sketch import load

BRUSHES = {   # (shape, bristle): a MyPaint brush; the bristle defaults to the first listed for the shape
    ("round", "soft"): "deevad/brush", ("round", "stiff"): "tanda/oil-03-paint",
    ("flat", "soft"): "classic/bulk", ("flat", "stiff"): "tanda/oil-01-paint",
    ("filbert", "soft"): "classic/bulk", ("filbert", "stiff"): "tanda/oil-03-paint",
    ("rigger", "soft"): "deevad/rigger_brush", ("mop", "soft"): "tanda/oil-06-paint",
    ("knife", "stiff"): "classic/knife",
}
DRY, GLAZE = "tanda/oil-01-paint", 0.3       # a dry stroke drags a bristle brush; a glaze is the brush, thinned
PRESSURE = {"light": 0.4, "medium": 0.75, "heavy": 1.0}
START, END = {"touch": 0.15, "press": 0.02}, {"lift": 0.05, "taper": 0.35}   # share of the stroke to ramp over
SPEED, STEP = 200.0, 1.0                      # mm/s the brush moves; mm between the points it is given


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def brush_for(brush, technique):
    if technique == "dry":
        return DRY
    shape, bristle = brush["shape"], brush.get("bristle")
    return BRUSHES.get((shape, bristle)) or next(v for (s, _), v in BRUSHES.items() if s == shape)


@functools.cache
def calibrate(preset):
    """How much to scale this brush's radius so that a stroke at medium pressure is as wide as asked:
    paint a test stroke, measure its width across the middle."""
    r, test = 10.0, Canvas(200, 120, (1, 1, 1))
    test.stroke(preset, r, (0, 0, 0), 1.0, [(20 + i, 60) for i in range(161)], [PRESSURE["medium"]] * 161, SPEED * 2.5)
    dark = 255 - test.pixels()[:, 90:110, 0].astype(float).mean(axis=1)
    width = (dark > dark.max() / 2).sum() if dark.max() > 0 else 2 * r
    return 2 * r / max(1, width)


def curve(pts, step):
    """Points about every step along the Catmull-Rom curve through pts; evenly along a straight line
    through two (the curve would bunch them at the ends)."""
    if len(pts) == 2:
        (x0, y0), (x1, y1) = pts
        n = max(1, math.ceil(math.dist(pts[0], pts[1]) / step))
        return [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]
    ext, out = [pts[0], *pts, pts[-1]], [tuple(pts[0])]
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = (np.array(p, float) for p in ext[i - 1:i + 3])
        n = max(1, math.ceil(np.linalg.norm(p2 - p1) / step))
        for k in range(1, n + 1):
            t = k / n
            out.append(tuple(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                    + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)))
    return out


def pressures(n, stroke):
    """The pressure at each of n points: the stroke's pressure, ramped in at its start and out at its end."""
    full = PRESSURE[stroke.get("pressure", "medium")]
    if stroke.get("technique") == "dry":             # dry brush: little paint, a light drag that breaks up
        full = min(full, PRESSURE["light"])
    ramp_in, ramp_out = START[stroke.get("start", "touch")], END[stroke.get("end", "lift")]
    out = []
    for i in range(n):
        u = i / max(1, n - 1)
        out.append(full * ease(min(1.0, u / ramp_in)) * ease(min(1.0, (1 - u) / ramp_out)) if u < 1 else 0.0)
    return out


def ease(t):
    """In and out smoothly, as a hand does."""
    return t * t * (3 - 2 * t)


def tracks(s, size):
    """The lines the brush follows, in mm: one for a stroke or a dab, rows for a fill."""
    if s["type"] == "stroke":
        return [s["path"]]
    if s["type"] == "dab":
        (x, y), a = s["at"], math.radians(s.get("angle", 0))
        dx, dy = 0.45 * size * math.cos(a), 0.45 * size * math.sin(a)
        return [[[x - dx, y - dy], [x + dx, y + dy]]]
    a, rows, y = s["area"], [], s["area"]["y"] + size / 4
    while y < a["y"] + a["height"]:
        row = [[a["x"], y], [a["x"] + a["width"], y]]
        rows.append(row if len(rows) % 2 == 0 else row[::-1])
        y += size / 2
    return rows


VIEWS = {"tilt": lambda im: im.rotate(15, resample=Image.BICUBIC, expand=True, fillcolor=(128, 128, 128)),
         "blur": lambda im: im.filter(ImageFilter.GaussianBlur(im.width * 0.012)),
         "flip": lambda im: im.transpose(Image.FLIP_LEFT_RIGHT),
         "far": lambda im: im.resize((160, round(160 * im.height / im.width)), Image.LANCZOS)}


def render(doc, px_per_mm=2.5):
    """Returns the painting (a Pillow image) and the IDs of the strokes painted, in the order painted."""
    c = doc["canvas"]
    w, h = round(c["width"] * px_per_mm), round(c["height"] * px_per_mm)
    canvas = Canvas(w, h, rgb(c["ground"]))
    drawn = []
    for p in doc["passes"]:
        for s in p["strokes"]:
            paint, brush = doc["paints"][s["paint"]], doc["brushes"][s["brush"]]  # a missing ID stops it here
            technique = s.get("technique", "normal")
            preset = brush_for(brush, technique)
            opacity = s.get("opacity", 1) * (GLAZE if technique == "glaze" else 1)
            if s["type"] == "fill":                  # rows overlap, about two coats: each row is one of them
                opacity = 1 - (1 - opacity) ** 0.5
            for track in tracks(s, brush["size"]):
                pts = [(x * px_per_mm, y * px_per_mm) for x, y in curve(track, STEP)]
                canvas.stroke(preset, brush["size"] / 2 * px_per_mm * calibrate(preset), rgb(paint["color"]), opacity,
                              pts, pressures(len(pts), s), SPEED * px_per_mm)
            drawn.append(s["id"])
    return Image.fromarray(canvas.pixels()), drawn


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pal")
    ap.add_argument("png")
    ap.add_argument("--px-per-mm", type=float, default=2.5)
    ap.add_argument("--seed", type=int, default=1, help="realizes each pass's freedom; the robot uses the same")
    ap.add_argument("--views", action="store_true", help="also write the painting seen other ways, for a fresh look")
    a = ap.parse_args()
    doc = realize(load(a.pal, a.seed), a.seed)
    image, drawn = render(doc, a.px_per_mm)
    Path(a.png).parent.mkdir(parents=True, exist_ok=True)
    image.save(a.png)
    if a.views:
        for name, view in VIEWS.items():
            view(image).save(a.png.replace(".png", f".{name}.png"))
    for p in doc["passes"]:
        kinds = Counter(s["type"] for s in p["strokes"])
        print(f"  {p['id']:<4} {p.get('name', ''):<32} " + ", ".join(f"{n} {k}" for k, n in sorted(kinds.items())))
    print(f"Painted {len(drawn)} strokes in {len(doc['passes'])} passes: {a.png} "
          f"({image.width} x {image.height} px){', and its views' if a.views else ''}")

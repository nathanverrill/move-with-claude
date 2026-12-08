"""The preview stage: PAL -> PNG with Cairo, so Claude (or anyone) can look at a painting.

    docker compose run --rm preview python3 tools/preview/render.py <in.pal.json> <out.png> [--px-per-mm 2.5]

Every stroke is drawn in order, with the paint's colour and the brush's size:
- a fill is the rectangle;
- a stroke is a smooth line through its points (Catmull-Rom, drawn as Bezier curves);
- a dab is a short touch, 0.9 brush widths long, in the direction of its angle.

Strokes end where their path ends (square ends): a choice of this renderer, which comes closer to
the tapered strokes the v1 baseline shows than round ends do, and not part of PAL. Opacity is the
alpha; a glaze is a thin veil (x0.3) and a dry stroke is broken (dashed, x0.7). It prints what it
drew, per pass and by type.
"""

import argparse
import json
import math
import sys
from collections import Counter

import cairo

TECHNIQUE_ALPHA = {"normal": 1.0, "dry": 0.7, "glaze": 0.3}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def smooth_path(cr, pts):
    """A Catmull-Rom curve through the points, as cubic Bezier segments."""
    cr.move_to(*pts[0])
    if len(pts) == 2:
        cr.line_to(*pts[1])
        return
    ext = [pts[0], *pts, pts[-1]]
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        cr.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                    p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])


def render(doc, px_per_mm=2.5):
    """Returns the Cairo surface and the IDs of the strokes drawn, in the order drawn."""
    if doc["pal"].split(".")[0] != "1":
        sys.exit(f"PAL {doc['pal']}: this renderer reads PAL 1.x")
    c = doc["canvas"]
    surface = cairo.ImageSurface(cairo.FORMAT_RGB24, round(c["width"] * px_per_mm), round(c["height"] * px_per_mm))
    cr = cairo.Context(surface)
    cr.scale(px_per_mm, px_per_mm)
    cr.set_source_rgb(*rgb(c["ground"]))
    cr.paint()
    drawn = []
    for p in doc["passes"]:
        for s in p["strokes"]:
            paint, brush = doc["paints"][s["paint"]], doc["brushes"][s["brush"]]  # a missing ID stops it here
            technique = s.get("technique", "normal")
            cr.set_source_rgba(*rgb(paint["color"]), s.get("opacity", 1) * TECHNIQUE_ALPHA[technique])
            if s["type"] == "fill":
                a = s["area"]
                cr.rectangle(a["x"], a["y"], a["width"], a["height"])
                cr.fill()
            else:
                size = brush["size"]
                if s["type"] == "stroke":
                    pts = s["path"]
                else:                                # a dab: 0.9 brush widths along its angle
                    (x, y), a = s["at"], math.radians(s.get("angle", 0))
                    dx, dy = 0.45 * size * math.cos(a), 0.45 * size * math.sin(a)
                    pts = [[x - dx, y - dy], [x + dx, y + dy]]
                cr.set_line_width(size)
                cr.set_line_cap(cairo.LINE_CAP_BUTT)  # this renderer's choice: see the top of this file
                cr.set_line_join(cairo.LINE_JOIN_ROUND)
                cr.set_dash([size * 0.8, size * 0.5] if technique == "dry" else [])
                smooth_path(cr, pts)
                cr.stroke()
            drawn.append(s["id"])
    return surface, drawn


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pal")
    ap.add_argument("png")
    ap.add_argument("--px-per-mm", type=float, default=2.5)
    a = ap.parse_args()
    doc = json.load(open(a.pal))
    surface, drawn = render(doc, a.px_per_mm)
    surface.write_to_png(a.png)
    for p in doc["passes"]:
        kinds = Counter(s["type"] for s in p["strokes"])
        print(f"  {p['id']:<4} {p.get('name', ''):<32} " + ", ".join(f"{n} {k}" for k, n in sorted(kinds.items())))
    print(f"Drew {len(drawn)} strokes in {len(doc['passes'])} passes: {a.png} "
          f"({surface.get_width()} x {surface.get_height()} px)")

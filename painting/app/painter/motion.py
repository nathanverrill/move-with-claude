"""A stroke plan as a motion path: where the brush tip is, and when. This is what a
controller for an arm would follow.

x, y are mm on the canvas from its top-left corner; z is mm above the canvas (0 = the
brush touches). The palette is left of the canvas, one well per colour; the brush dips
in the right well whenever the colour changes. Strokes are followed point to point; a
wash is painted in rows.
"""

import math

LIFT = 15                    # mm above the canvas when moving between strokes
TRAVEL, PAINT = 400, 150     # mm/s
WELL_COLUMNS = (-115, -85, -55)   # mm: the palette's columns of paint wells, left of the canvas
HOME = (-85, 0)                   # mm: where the brush rests, above the palette


def tracks(s):
    """The lines the brush paints for one stroke from a plan."""
    if s["kind"] == "stroke":
        return [s["pts"]]
    if s["kind"] == "dab":
        x, y = s["pts"][0]
        return [[[x - s["size"] * 0.45, y], [x + s["size"] * 0.45, y]]]
    x, y, w, h = s["rect"]  # wash: rows back and forth, each half a brush apart
    edge = min(s["size"] * 0.3, h / 2)
    rows = max(1, math.ceil((h - 2 * edge) / (s["size"] * 0.55)) + 1)
    out = []
    for i in range(rows):
        ry = y + edge + (h - 2 * edge) * (i / (rows - 1) if rows > 1 else 0.5)
        out.append([[x, ry], [x + w, ry]] if i % 2 == 0 else [[x + w, ry], [x, ry]])
    return out


def palette(strokes):
    """One well per colour, in order of first use: [{color, x, y}], filled column by column."""
    colors = list(dict.fromkeys(s["color"] for s in strokes))
    rows = max(1, math.ceil(len(colors) / len(WELL_COLUMNS)))
    step = min(24, 420 / rows)
    return [{"color": c, "x": WELL_COLUMNS[i % len(WELL_COLUMNS)], "y": round(15 + (i // len(WELL_COLUMNS)) * step, 1)}
            for i, c in enumerate(colors)]


def path(strokes, wells=None):
    """Waypoints {t, x, y, z}, with "brush" on the first waypoint after each dip."""
    wells = {w["color"]: (w["x"], w["y"]) for w in (wells or palette(strokes))}
    t, (x, y, z) = 0.0, (*HOME, LIFT)
    moves = [{"t": 0, "x": x, "y": y, "z": z}]

    def go(nx, ny, nz, speed, **extra):
        nonlocal t, x, y, z
        t += math.dist((x, y, z), (nx, ny, nz)) / speed
        x, y, z = nx, ny, nz
        moves.append({"t": round(t, 3), "x": round(x, 2), "y": round(y, 2), "z": z, **extra})

    brush = None
    for s in strokes:
        b = {k: s[k] for k in ("color", "size", "opacity", "brush")}
        if b != brush:  # new paint: dip in its well
            well = wells[b["color"]]
            go(*well, LIFT, TRAVEL)
            go(*well, 0, TRAVEL)
            go(*well, LIFT, TRAVEL, brush=b)
            brush = b
        for line in tracks(s):
            go(*line[0], LIFT, TRAVEL)
            go(*line[0], 0, TRAVEL)
            for px, py in line[1:]:
                go(px, py, 0, PAINT)
            go(x, y, LIFT, TRAVEL)
    go(*HOME, LIFT, TRAVEL)
    return moves

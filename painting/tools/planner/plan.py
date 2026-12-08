"""The planner: PAL + studio -> toolpath (contracts/toolpath/TOOLPATH.md).

    docker compose run --rm planner python tools/planner/plan.py <in.pal.json> <studio.json> <out.toolpath.json>

This planner's choices, which are not part of PAL or the toolpath contract (an adapter must not
rely on them):
- PAL's order is kept exactly: the order paint goes on is an artistic choice.
- Between strokes the brush lifts LIFT mm and travels at TRAVEL mm/s; it paints at PAINT mm/s.
- It comes down fast to APPROACH mm above the surface, then slowly (TOUCH mm/s) for the last
  APPROACH mm, so the brush lands gently instead of plunging (robot-brushwork: a plunge splays it).
- It dips whenever the paint or brush changes, in that paint's well.
- A stroke follows PAL's smooth curve through its points (Catmull-Rom, sampled every STEP mm);
  a dab is a touch 0.9 brush widths long along its angle; a fill is covered in rows half a brush
  apart, back and forth.
- Wells: one per paint, in order of first use, in a grid on the palette.
"""

import json
import math
import sys

LIFT, TRAVEL, PAINT, STEP = 15.0, 400.0, 150.0, 5.0   # mm, mm/s, mm/s, mm
APPROACH, TOUCH = 5.0, 20.0                          # mm, mm/s


def to_workspace(pose, x, y, z):
    """A point in a surface frame (canvas or palette), in the workspace frame."""
    return [pose["origin"][i] + x * pose["x_axis"][i] + y * pose["y_axis"][i] + z * pose["normal"][i] for i in range(3)]


def curve(pts):
    """PAL's smooth curve through the points (Catmull-Rom), sampled about every STEP mm."""
    if len(pts) == 2:
        return [list(pts[0]), list(pts[1])]
    ext, out = [pts[0], *pts, pts[-1]], [list(pts[0])]
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        n = max(1, math.ceil(math.dist(p1, p2) / STEP))
        for k in range(1, n + 1):
            t = k / n
            out.append([0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                               + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)])
    return out


def tracks(s, size):
    """The lines the brush paints for one PAL stroke, in the canvas frame."""
    if s["type"] == "stroke":
        return [curve(s["path"])]
    if s["type"] == "dab":
        a = math.radians(s.get("angle", 0))
        dx, dy = 0.45 * size * math.cos(a), 0.45 * size * math.sin(a)
        (x, y) = s["at"]
        return [[[x - dx, y - dy], [x + dx, y + dy]]]
    r = s["area"]                                    # fill: rows half a brush apart, back and forth
    edge = min(size / 2, r["height"] / 2)
    rows = max(1, math.ceil((r["height"] - 2 * edge) / (size * 0.5)) + 1)
    out = []
    for i in range(rows):
        y = r["y"] + edge + ((r["height"] - 2 * edge) * i / (rows - 1) if rows > 1 else 0)
        row = [[r["x"], y], [r["x"] + r["width"], y]]
        out.append(row if i % 2 == 0 else row[::-1])
    return out


def wells_for(pal, palette):
    """One well per paint, in order of first use, in a grid across the palette."""
    used = list(dict.fromkeys(s["paint"] for p in pal["passes"] for s in p["strokes"]))
    cols = max(1, math.floor(math.sqrt(len(used) * palette["width"] / palette["height"])))
    rows = math.ceil(len(used) / cols)
    dx, dy = palette["width"] / cols, palette["height"] / rows
    return {pid: [round(dx * (i % cols + 0.5), 2), round(dy * (i // cols + 0.5), 2)] for i, pid in enumerate(used)}


def plan(pal, studio, source=""):
    if pal["pal"].split(".")[0] != "1":
        sys.exit(f"PAL {pal['pal']}: this planner reads PAL 1.x")
    canvas, palette = studio["canvas"], studio["palette"]
    wells = wells_for(pal, palette)
    segments = []
    state = {"t": 0.0, "at": to_workspace(palette, palette["width"] / 2, palette["height"] / 2, LIFT * 4)}

    def r(v):
        return [round(state["t"], 3), *(round(c, 2) for c in v)]

    def leg(points, frame_pose, speed):
        """Waypoints along these surface-frame points, timed at this speed; returns them."""
        out = [r(points[0])]
        for a, b in zip(points, points[1:]):
            state["t"] += math.dist(a, b) / speed
            out.append(r(b))
        state["at"] = to_workspace(frame_pose, *points[-1])
        return out

    def down(x, y, frame_pose):
        """From LIFT above (x, y) down to the surface: fast, then slowly for the last APPROACH mm."""
        return leg([[x, y, LIFT], [x, y, APPROACH]], frame_pose, TRAVEL) + leg([[x, y, APPROACH], [x, y, 0]], frame_pose, TOUCH)[1:]

    def travel_to(target):
        start = state["at"]
        out = [r(start)]
        state["t"] += math.dist(start, target) / TRAVEL
        out.append(r(target))
        state["at"] = target
        segments.append({"kind": "travel", "frame": "workspace", "points": out})

    loaded = None
    for p in pal["passes"]:
        for s in p["strokes"]:
            brush = pal["brushes"][s["brush"]]
            if loaded != (s["paint"], s["brush"]):        # new paint or brush: dip in its well
                wx, wy = wells[s["paint"]]
                travel_to(to_workspace(palette, wx, wy, LIFT))
                segments.append({"kind": "dip", "frame": "palette", "paint": s["paint"], "brush": s["brush"],
                                 "points": down(wx, wy, palette) + leg([[wx, wy, 0], [wx, wy, LIFT]], palette, TRAVEL)[1:]})
                loaded = (s["paint"], s["brush"])
            for line in tracks(s, brush["size"]):
                (x0, y0), (xn, yn) = line[0], line[-1]
                travel_to(to_workspace(canvas, x0, y0, LIFT))
                pts = down(x0, y0, canvas)
                pts += leg([[x, y, 0] for x, y in line], canvas, PAINT)[1:]
                pts += leg([[xn, yn, 0], [xn, yn, LIFT]], canvas, TRAVEL)[1:]
                segments.append({"kind": "paint", "frame": "canvas", "stroke": s["id"], "paint": s["paint"],
                                 "brush": s["brush"], "points": pts})
    return {"toolpath": "1.0", "source": {"pal": source, "title": pal.get("title", "")}, "studio": studio,
            "wells": wells, "segments": segments}


def dump(tp):
    """JSON with one segment per line."""
    head = {k: v for k, v in tp.items() if k != "segments"}
    body = ",\n".join("  " + json.dumps(s, separators=(",", ":")) for s in tp["segments"])
    return json.dumps(head, indent=1)[:-2] + ',\n "segments": [\n' + body + "\n ]\n}\n"


if __name__ == "__main__":
    pal_path, studio_path, out = sys.argv[1:4]
    tp = plan(json.load(open(pal_path)), json.load(open(studio_path)), pal_path)
    open(out, "w").write(dump(tp))
    kinds = {k: sum(1 for s in tp["segments"] if s["kind"] == k) for k in ("travel", "dip", "paint")}
    t = tp["segments"][-1]["points"][-1][0]
    print(f"{out}: {len(tp['segments'])} segments ({kinds['paint']} paint, {kinds['dip']} dips, "
          f"{kinds['travel']} travel), {len(tp['wells'])} wells, {t / 60:.1f} minutes of brush motion")

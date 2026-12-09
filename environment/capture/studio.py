"""The hand-off to a task: a studio file (painting/contracts/studio/) from a room scene, saying where in
the scanned room the canvas, the palette and the robot are.

    docker compose run --rm --entrypoint python capture studio.py scenes/whiteboard-panda.xml \\
        [--canvas 600x450] > studios/whiteboard.studio.json

From the scene (see scenes/whiteboard-panda.xml): the painting surface (the box site "surface" that
find_surface.py finds) and where the Panda stands (the frame it is attached in). The canvas is
centred on the surface; the palette lies on the robot's table, PALETTE_SIDE to its left. Millimetres,
in the scene's world frame (z up).
"""

import argparse
import json
import math
import xml.etree.ElementTree as ET

import numpy as np

PALETTE, PALETTE_SIDE = (200, 300), 400       # palette width, height; how far to the robot's left (mm)


def unit(v):
    return v / np.linalg.norm(v)


def studio(scene, canvas_w, canvas_h):
    root = ET.parse(scene).getroot()
    site = root.find(".//site[@name='surface']")
    centre = np.array(site.get("pos").split(), float) * 1000
    ax = np.array(site.get("xyaxes").split(), float)
    x = unit(ax[:3])
    up = unit(ax[3:] - (ax[3:] @ x) * x)          # up the surface, square to x
    normal = np.cross(x, up)                      # out of the surface, into the room
    frame = next(f for f in root.iter("frame") if f.find("attach[@model='panda']") is not None)
    base = np.array(frame.get("pos").split(), float) * 1000
    facing = float((frame.get("euler") or "0 0 0").split()[2])
    if normal @ (base - centre) < 0:              # the canvas faces the robot
        normal = -normal

    a = math.radians(facing)                      # the robot's forward and left, on its table
    forward, left = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
    pw, ph = PALETTE
    middle = base + left * PALETTE_SIDE
    mm = lambda v: [round(float(c), 1) for c in v]
    unit_ = lambda v: [round(float(c), 4) for c in v]
    return {"studio": "1.1",
            "canvas": {"origin": mm(centre - x * canvas_w / 2 + up * canvas_h / 2), "x_axis": unit_(x),
                       "y_axis": unit_(-up), "normal": unit_(normal)},
            "palette": {"origin": mm(middle - forward * pw / 2 + left * ph / 2), "x_axis": unit_(forward),
                        "y_axis": unit_(-left), "normal": [0, 0, 1], "width": pw, "height": ph},
            "robot": {"base": mm(base), "facing": facing}}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scene")
    ap.add_argument("--canvas", default="600x450", help="the canvas's width x height in mm")
    a = ap.parse_args()
    w, h = map(float, a.canvas.split("x"))
    print(json.dumps(studio(a.scene, w, h), indent=1))

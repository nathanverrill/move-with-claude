"""Find a painting surface in a scan: the largest bright, flat, upright patch (a whiteboard,
a canvas, a sheet of paper on a wall). Prints a <site> for the scene, with trimesh.

    python find_surface.py out/Whiteboard/Whiteboard.obj

The site is the patch's bounding rectangle in its own plane: x across it, y up it, z out of it.
"""

import sys

import numpy as np
import trimesh

BRIGHT, GREY = 150, 45   # mean colour above this, and channels within this of each other: white-ish


def main(obj):
    m = trimesh.load(obj, force="mesh")
    colour = m.visual.to_color().vertex_colors[:, :3].astype(float)[m.faces].mean(1)
    upright = abs(m.face_normals[:, 2]) < 0.3
    pick = (colour.mean(1) > BRIGHT) & (np.ptp(colour, 1) < GREY) & upright
    pairs = m.face_adjacency[pick[m.face_adjacency].all(1)]
    patch = max(trimesh.graph.connected_components(pairs, min_len=50, nodes=np.nonzero(pick)[0]),
                key=lambda faces: m.area_faces[faces].sum())
    points = m.triangles[patch].reshape(-1, 3)
    origin, z = trimesh.points.plane_fit(points)
    if z @ (m.centroid - origin) < 0:  # face into the room
        z = -z
    x = np.cross([0, 0, 1], z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    u, v = (points - origin) @ x, (points - origin) @ y
    centre = origin + x * (u.min() + u.max()) / 2 + y * (v.min() + v.max()) / 2

    def f(a):
        return " ".join(f"{c:.3f}" for c in a)

    print(f"{m.area_faces[patch].sum():.2f} m2 of white, {np.ptp(u):.2f} m wide, {np.ptp(v):.2f} m tall, "
          f"leaning back {np.degrees(np.arcsin(z[2])):.0f} degrees")
    print(f'<site name="surface" type="box" pos="{f(centre)}" xyaxes="{f(x)} {f(y)}" '
          f'size="{np.ptp(u) / 2:.3f} {np.ptp(v) / 2:.3f} .002" rgba=".2 .6 1 .3"/>')


if __name__ == "__main__":
    main(sys.argv[1])

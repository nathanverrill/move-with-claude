"""docker compose run --rm --entrypoint python capture -m unittest test_capture"""

import tempfile
import unittest
from pathlib import Path

import mujoco
import numpy as np
import trimesh
from PIL import Image

from capture import convert


def textured_room():
    """A 4 x 2.5 x 3 m room, y-up and textured, as a phone scanning app exports it."""
    room = trimesh.creation.box([4, 2.5, 3])
    room.invert()  # seen from inside
    image = Image.fromarray(np.random.default_rng(0).integers(0, 255, (64, 64, 3), dtype=np.uint8))
    room.visual = trimesh.visual.TextureVisuals(uv=room.vertices[:, [0, 2]] / 4 + 0.5, image=image)
    return room


class ConvertTest(unittest.TestCase):
    def test_a_glb_scan_becomes_an_upright_textured_mujoco_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "room.glb"
            textured_room().export(src)
            xml = convert(src, Path(tmp) / "out")
            m = mujoco.MjModel.from_xml_path(str(xml))
            self.assertEqual(m.ntex, 1)
            self.assertGreater(m.nmesh, 1)  # the scan, and convex parts of it for collisions
            lo, hi = trimesh.load(Path(tmp) / "out/room/room.obj", force="mesh").bounds
            np.testing.assert_allclose(lo, [-2, -1.5, 0], atol=1e-6)  # centred, floor on z = 0
            np.testing.assert_allclose(hi, [2, 1.5, 2.5], atol=1e-6)  # the 2.5 m height is z

    def test_a_usdz_scan_converts_too(self):
        from pxr import Usd, UsdGeom, UsdUtils
        with tempfile.TemporaryDirectory() as tmp:
            stage = Usd.Stage.CreateNew(str(Path(tmp) / "room.usdc"))
            UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.y)
            stage.SetDefaultPrim(UsdGeom.Xform.Define(stage, "/room").GetPrim())
            box = trimesh.creation.box([1, 0.8, 0.5])  # RoomPlan's furniture is boxes, as meshes
            mesh = UsdGeom.Mesh.Define(stage, "/room/table")
            mesh.CreatePointsAttr(box.vertices.tolist())
            mesh.CreateFaceVertexCountsAttr([3] * len(box.faces))
            mesh.CreateFaceVertexIndicesAttr(box.faces.flatten().tolist())
            mesh.CreateDisplayColorAttr([(0.8, 0.5, 0.3)])
            stage.Save()
            UsdUtils.CreateNewUsdzPackage(str(Path(tmp) / "room.usdc"), str(Path(tmp) / "room.usdz"))
            xml = convert(Path(tmp) / "room.usdz", Path(tmp) / "out")
            m = mujoco.MjModel.from_xml_path(str(xml))
            self.assertEqual(m.nmesh, 2)  # the box, and its one convex part


if __name__ == "__main__":
    unittest.main()


class StudioTest(unittest.TestCase):
    def test_the_whiteboard_scene_becomes_a_studio(self):
        from studio import studio
        s = studio("scenes/whiteboard-panda.xml", 600, 450)
        c, p, r = s["canvas"], s["palette"], s["robot"]
        centre = np.array(c["origin"]) + np.array(c["x_axis"]) * 300 + np.array(c["y_axis"]) * 225
        self.assertLess(np.linalg.norm(centre - [-199, 472, 1207]), 1)          # centred on the surface
        self.assertGreater(np.dot(c["normal"], np.array(r["base"]) - centre), 0)  # facing the robot
        self.assertLess(c["y_axis"][2], 0)                                        # y runs down the canvas
        self.assertEqual(p["origin"][2], r["base"][2])                            # the palette on the robot's table
        self.assertEqual((r["base"], r["facing"]), ([-437.0, 90.0, 760.0], 58.1))

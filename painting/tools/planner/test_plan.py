"""The planner turns the squirrel baseline into a continuous, correctly ordered toolpath.
Run from painting/: docker compose run --rm planner python -m unittest discover -s tools/planner"""

import json
import math
import unittest
from pathlib import Path

import plan

ROOT = Path(__file__).resolve().parents[2]


class SquirrelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pal = json.loads((ROOT / "baseline/squirrel/squirrel.pal.json").read_text())
        cls.studio = json.loads((ROOT / "contracts/studio/easel.studio.json").read_text())
        cls.tp = plan.plan(cls.pal, cls.studio)
        cls.strokes = [s for p in cls.pal["passes"] for s in p["strokes"]]

    def ws(self, seg, pt):
        """A waypoint of a segment, in the workspace frame."""
        if seg["frame"] == "workspace":
            return pt[1:]
        return plan.to_workspace(self.studio[seg["frame"]], *pt[1:])

    def test_every_stroke_is_painted_in_pal_order(self):
        painted = list(dict.fromkeys(s["stroke"] for s in self.tp["segments"] if s["kind"] == "paint"))
        self.assertEqual(painted, [s["id"] for s in self.strokes])

    def test_time_runs_forward_and_has_no_gaps(self):
        pts = [pt for seg in self.tp["segments"] for pt in seg["points"]]
        self.assertTrue(all(b[0] >= a[0] for a, b in zip(pts, pts[1:])))
        for a, b in zip(self.tp["segments"], self.tp["segments"][1:]):
            self.assertAlmostEqual(a["points"][-1][0], b["points"][0][0], places=2)

    def test_the_path_is_continuous_across_frames(self):
        for a, b in zip(self.tp["segments"], self.tp["segments"][1:]):
            gap = math.dist(self.ws(a, a["points"][-1]), self.ws(b, b["points"][0]))
            self.assertLess(gap, 0.05, (a["kind"], b["kind"], gap))

    def test_strokes_are_painted_where_pal_puts_them(self):
        by_id = {s["id"]: s for s in self.strokes}
        for seg in self.tp["segments"]:
            if seg["kind"] != "paint" or by_id[seg["stroke"]]["type"] != "stroke":
                continue
            touching = [pt[1:3] for pt in seg["points"] if pt[3] == 0]
            path = by_id[seg["stroke"]]["path"]
            self.assertLess(math.dist(touching[0], path[0]), 0.01)
            self.assertLess(math.dist(touching[-1], path[-1]), 0.01)

    def test_dips_bring_the_right_paint_from_its_own_well(self):
        loaded = None
        for seg in self.tp["segments"]:
            if seg["kind"] == "dip":
                well = self.tp["wells"][seg["paint"]]
                self.assertIn([well[0], well[1], 0], [pt[1:] for pt in seg["points"]])
                loaded = (seg["paint"], seg["brush"])
            elif seg["kind"] == "paint":
                self.assertEqual((seg["paint"], seg["brush"]), loaded, seg["stroke"])
        palette = self.studio["palette"]
        for x, y in self.tp["wells"].values():
            self.assertTrue(0 < x < palette["width"] and 0 < y < palette["height"])
        self.assertEqual(len(self.tp["wells"]), len(self.pal["paints"]))


if __name__ == "__main__":
    unittest.main()

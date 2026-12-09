"""The Panda paints the start of the squirrel baseline closely.
Run from painting/: docker compose run --rm painting python -m unittest discover -s tools"""

import json
import tempfile
import unittest
from pathlib import Path

import robot as run
from plan import plan

ROOT = Path(__file__).resolve().parents[1]


class SquirrelStartTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pal = json.loads((ROOT / "baseline/squirrel/squirrel.pal.json").read_text())
        cls.tp = plan(pal, json.loads((ROOT / "contracts/studio/easel.studio.json").read_text()))
        cls.result = run.run(cls.tp, pal, 30, str(Path(tempfile.mkdtemp()) / "t.rrd"))

    def test_every_stroke_and_dip(self):
        s = self.result["summary"]
        self.assertGreater(s["strokes"], 0)
        self.assertEqual(s["strokes_touched"], s["strokes"])
        self.assertEqual(s["dips_reached"], s["dips"])
        self.assertFalse([f for f in self.result["failures"] if f["kind"] in ("unreachable", "no_contact", "missed_dip")])

    def test_close_to_the_plan(self):
        s = self.result["summary"]
        self.assertLess(s["error_mm_mean"], 2.0)
        self.assertGreater(s["contact_fraction_mean"], 0.95)

    def test_strokes_in_toolpath_order(self):
        planned = [g["stroke"] for g in self.tp["segments"] if g["kind"] == "paint"]
        done = [s["stroke"] for s in self.result["strokes"]]
        self.assertEqual(done, planned[:len(done)])


if __name__ == "__main__":
    unittest.main()

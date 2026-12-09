"""The Panda follows the start of the squirrel baseline's toolpath closely.
Run from painting/, after planning the toolpath:
    docker compose run --rm robot-panda python -m unittest discover -s tools/robot-panda"""

import json
import tempfile
import unittest
from pathlib import Path

import run

ROOT = Path(__file__).resolve().parents[2]
TOOLPATH = ROOT / "baseline/squirrel/squirrel.toolpath.json"


class SquirrelStartTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tp = json.loads(TOOLPATH.read_text())
        pal = json.loads((ROOT / cls.tp["source"]["pal"]).read_text())
        cls.result = run.run(cls.tp, pal, 30, str(Path(tempfile.mkdtemp()) / "t.rrd"), str(TOOLPATH))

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

"""The squirrel baseline converts to the PAL document in the repo, stroke for stroke.
Run from painting/: docker compose run --rm painting python -m unittest discover -s tools"""

import json
import unittest
from pathlib import Path

from v1_to_pal import convert, dump

BASE = Path(__file__).resolve().parents[1] / "baseline" / "squirrel"


class SquirrelTest(unittest.TestCase):
    def setUp(self):
        self.doc = convert([BASE / "plans" / f"p{i}" for i in range(1, 7)],
                           "Squirrel in an autumn tree, morning (after Monet)", 600, 450, "naples-yellow/titanium-white:0.5")

    def test_same_as_the_baseline_document(self):
        self.assertEqual(dump(self.doc), (BASE / "squirrel.pal.json").read_text())

    def test_passes_and_strokes(self):
        self.assertEqual([len(p["strokes"]) for p in self.doc["passes"]], [1496, 10, 1382, 1090, 18, 564])
        ids = [s["id"] for p in self.doc["passes"] for s in p["strokes"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_paint_and_brush_exists(self):
        for p in self.doc["passes"]:
            for s in p["strokes"]:
                self.assertIn(s["paint"], self.doc["paints"])
                self.assertIn(s["brush"], self.doc["brushes"])

    def test_v1_washes_become_fills_with_two_coats_of_coverage(self):
        fills = [s for p in self.doc["passes"] for s in p["strokes"] if s["type"] == "fill"]
        self.assertEqual(len(fills), 8)
        self.assertEqual(fills[0]["opacity"], round(1 - (1 - 0.9) ** 2, 4))   # v1: brush ... 0.9, wash

    def test_colours_as_v1_mixed_them(self):
        self.assertEqual(self.doc["canvas"]["ground"], "#f2e5c5")
        self.assertEqual(self.doc["paints"]["cerulean/titanium-white:0.65"]["color"], "#b4cfdd")


if __name__ == "__main__":
    unittest.main()

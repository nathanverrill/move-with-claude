"""The preview paints every stroke of the squirrel baseline in order, with real brushes, and the way a
stroke is handled changes its mark.
Run from painting/: docker compose run --rm preview python3 -m unittest discover -s tools/preview"""

import json
import unittest
from pathlib import Path

import numpy as np

import render

PAL = Path(__file__).resolve().parents[2] / "baseline" / "squirrel" / "squirrel.pal.json"


def mark(stroke, shape="round"):
    """One stroke on a small white canvas; returns how dark each pixel is (0-255)."""
    doc = {"pal": "1.4", "canvas": {"width": 100, "height": 40, "ground": "#ffffff"}, "paints": {"ink": {"color": "#000000"}},
           "brushes": {"b": {"shape": shape, "size": 8}},
           "passes": [{"id": "p", "strokes": [{"id": "s", "type": "stroke", "paint": "ink", "brush": "b",
                                              "path": [[10, 20], [90, 20]], **stroke}]}]}
    surface, _ = render.render(doc, 2.5)
    px = np.ndarray((surface.get_height(), surface.get_stride() // 4, 4), np.uint8, surface.get_data())[:, :surface.get_width(), :3]
    return 255 - px.mean(axis=2)


def width_at(dark, x_mm):
    return (dark[:, round(x_mm * 2.5)] > 128).sum() / 2.5


class SquirrelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(PAL.read_text())
        cls.surface, cls.drawn = render.render(cls.doc, 2.5)

    def test_every_stroke_in_order(self):
        ids = [s["id"] for p in self.doc["passes"] for s in p["strokes"]]
        self.assertEqual(len(ids), 4560)
        self.assertEqual(self.drawn, ids)

    def test_size_and_the_squirrel_is_there(self):
        self.assertEqual((self.surface.get_width(), self.surface.get_height()), (1500, 1125))
        # the middle of the tail, at (292, 205) mm, is the squirrel's orange
        px = np.ndarray((1125, self.surface.get_stride() // 4, 4), np.uint8, self.surface.get_data())
        b, g, r, _ = px[round(205 * 2.5), round(292 * 2.5)]
        self.assertTrue(r > g > b, (r, g, b))


class HandlingTest(unittest.TestCase):
    def test_every_shape_has_a_brush(self):
        for shape in ("round", "flat", "filbert", "rigger", "mop", "knife"):
            self.assertTrue(render.brush_for({"shape": shape, "size": 5}, "normal"))

    def test_medium_pressure_paints_the_brush_size(self):
        self.assertAlmostEqual(width_at(mark({}), 50), 8, delta=2)

    def test_heavier_pressure_makes_a_wider_mark(self):
        self.assertLess(width_at(mark({"pressure": "light"}), 50), width_at(mark({"pressure": "heavy"}), 50))

    def test_a_taper_ends_thinner_than_a_lift(self):
        self.assertLess(width_at(mark({"end": "taper"}), 85), width_at(mark({"end": "lift"}), 85))

    def test_a_press_starts_fuller_than_a_touch(self):
        self.assertLess(width_at(mark({"start": "touch"}), 13), width_at(mark({"start": "press"}), 13))

    def test_a_glaze_is_a_thin_veil(self):
        self.assertLess(mark({"technique": "glaze"}).max(), mark({}).max() * 0.6)


if __name__ == "__main__":
    unittest.main()

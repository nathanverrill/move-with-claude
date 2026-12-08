"""The preview draws every stroke of the squirrel baseline, in order, with its own properties.
Run from painting/: docker compose run --rm preview python3 -m unittest discover -s tools/preview"""

import json
import unittest
from pathlib import Path
from unittest import mock

import cairo
import render

PAL = Path(__file__).resolve().parents[2] / "baseline" / "squirrel" / "squirrel.pal.json"


class Recorder(cairo.Context):
    """A Cairo context that also records what each stroke was drawn with."""
    log = []

    def set_source_rgba(self, r, g, b, a):
        Recorder.log.append({"rgba": (round(r * 255), round(g * 255), round(b * 255), round(a, 4))})
        super().set_source_rgba(r, g, b, a)

    def set_line_width(self, w):
        Recorder.log[-1]["width"] = w
        super().set_line_width(w)

    def set_line_cap(self, cap):
        Recorder.log[-1]["cap"] = cap
        super().set_line_cap(cap)


class SquirrelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(PAL.read_text())
        Recorder.log = []
        with mock.patch.object(render.cairo, "Context", Recorder):
            cls.surface, cls.drawn = render.render(cls.doc, 2.5)

    def test_every_stroke_in_order(self):
        ids = [s["id"] for p in self.doc["passes"] for s in p["strokes"]]
        self.assertEqual(len(ids), 4560)
        self.assertEqual(self.drawn, ids)

    def test_every_stroke_with_its_properties(self):
        strokes = [s for p in self.doc["passes"] for s in p["strokes"]]
        self.assertEqual(len(Recorder.log), len(strokes))
        for s, got in zip(strokes, Recorder.log):
            paint, brush = self.doc["paints"][s["paint"]], self.doc["brushes"][s["brush"]]
            h = paint["color"]
            alpha = s.get("opacity", 1) * render.TECHNIQUE_ALPHA[s.get("technique", "normal")]
            self.assertEqual(got["rgba"], (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), round(alpha, 4)), s["id"])
            if s["type"] != "fill":
                self.assertEqual(got["width"], brush["size"], s["id"])
                cap = cairo.LINE_CAP_ROUND if brush["shape"] == "round" else cairo.LINE_CAP_BUTT
                self.assertEqual(got["cap"], cap, s["id"])

    def test_size_and_the_squirrel_is_there(self):
        self.assertEqual((self.surface.get_width(), self.surface.get_height()), (1500, 1125))
        # the middle of the tail, at (292, 205) mm, is the squirrel's orange: red over green over blue
        data, stride = self.surface.get_data(), self.surface.get_stride()
        i = round(205 * 2.5) * stride + round(292 * 2.5) * 4   # Cairo stores pixels as B, G, R, x
        b, g, r = data[i], data[i + 1], data[i + 2]
        self.assertTrue(r > g > b and r > 150, (r, g, b))


class DabAngleTest(unittest.TestCase):
    def test_a_dab_points_where_its_angle_says(self):
        def painted(angle):  # which of two spots, right of and below a dab at (50, 50), gets paint
            doc = {"pal": "1.1", "canvas": {"width": 100, "height": 100, "ground": "#ffffff"},
                   "paints": {"k": {"color": "#000000"}}, "brushes": {"b": {"shape": "round", "size": 20}},
                   "passes": [{"id": "p1", "strokes": [{"id": "p1.1", "type": "dab", "paint": "k", "brush": "b",
                                                        "at": [50, 50], "angle": angle}]}]}
            surface, _ = render.render(doc, 1)
            data, stride = surface.get_data(), surface.get_stride()
            return [data[y * stride + x * 4] < 128 for x, y in ((68, 50), (50, 68))]
        self.assertEqual(painted(0), [True, False])
        self.assertEqual(painted(90), [False, True])


if __name__ == "__main__":
    unittest.main()

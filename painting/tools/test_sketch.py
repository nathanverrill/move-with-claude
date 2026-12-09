"""A sketch in SVG becomes PAL: one pass per group, marks inside their shapes, attributes inherited.
Run from painting/: docker compose run --rm painting python -m unittest discover -s tools"""

import json
import tempfile
import unittest
from pathlib import Path

import jsonschema
from shapely.geometry import Point, Polygon

from sketch import to_pal

SKETCH = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 450" data-ground="#e9dcc3">
  <g id="sky" data-name="the sky" data-freedom="loose" data-touch="wash" data-brush="flat 40 soft">
    <rect x="0" y="0" width="600" height="200" fill="#8f88b8"/></g>
  <g id="rock" data-name="the rock" data-touch="dabs" data-brush="round 10 stiff" data-colors="#4a3a5e #5b4466">
    <polygon points="300,250 500,250 500,400 300,400"/>
    <rect x="50" y="250" width="100" height="100" fill="#123456" data-edge="crisp"/></g>
  <g id="mast" data-name="a mast" data-brush="rigger 3"><line x1="100" y1="100" x2="100" y2="300" stroke="#222222" data-end="taper"/></g>
</svg>"""


class SketchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as f:
            f.write(SKETCH)
        cls.doc = to_pal(f.name)
        cls.passes = {p["id"]: p for p in cls.doc["passes"]}

    def test_a_valid_painting_with_a_pass_per_group(self):
        jsonschema.validate(self.doc, json.loads((Path(__file__).parents[1] / "contracts/pal/pal.schema.json").read_text()))
        self.assertEqual(list(self.passes), ["sky", "rock", "mast"])
        self.assertEqual((self.passes["sky"]["name"], self.passes["sky"]["freedom"]), ("the sky", "loose"))
        self.assertEqual(self.doc["canvas"], {"width": 600, "height": 450, "ground": "#e9dcc3"})

    def test_a_wash_is_thin_sweeps_across_its_shape_spilling_a_little(self):
        rows = self.passes["sky"]["strokes"]
        self.assertGreater(len(rows), 5)
        self.assertTrue(all(s["brush"] == "flat-40-soft" and s["opacity"] == 0.7 for s in rows))
        self.assertTrue(all(-30 <= p[1] <= 230 for s in rows for p in s["path"]))   # half a brush, and a wobble

    def test_dabs_land_in_their_shape_softly_or_crisply_in_its_colours(self):
        soft = Polygon([(300, 250), (500, 250), (500, 400), (300, 400)]).buffer(5.01)
        crisp = Polygon([(50, 250), (150, 250), (150, 350), (50, 350)])
        dabs = self.passes["rock"]["strokes"]
        self.assertGreater(len(dabs), 50)
        self.assertTrue(all(soft.contains(Point(s["at"])) or crisp.contains(Point(s["at"])) for s in dabs))
        self.assertTrue(any(not Polygon([(300, 250), (500, 250), (500, 400), (300, 400)]).contains(Point(s["at"]))
                            and soft.contains(Point(s["at"])) for s in dabs))          # some spill past the edge
        self.assertEqual({s["paint"] for s in dabs}, {"#4a3a5e", "#5b4466", "#123456"} & {s["paint"] for s in dabs})

    def test_sparse_marks_cover_less(self):
        sparse = SKETCH.replace('data-touch="dabs"', 'data-touch="dabs" data-density="sparse"')
        with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as f:
            f.write(sparse)
        fewer = {p["id"]: p for p in to_pal(f.name)["passes"]}["rock"]["strokes"]
        self.assertLess(len(fewer), len(self.passes["rock"]["strokes"]) / 4)

    def test_a_sparse_wash_is_thinner_not_gappier(self):
        thin = SKETCH.replace('data-touch="wash"', 'data-touch="wash" data-density="sparse"')
        with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as f:
            f.write(thin)
        rows = {p["id"]: p for p in to_pal(f.name)["passes"]}["sky"]["strokes"]
        self.assertGreater(len(rows), len(self.passes["sky"]["strokes"]) * 0.8)
        self.assertLess(rows[0]["opacity"], 0.5)

    def test_marks_vary_as_a_hand_does(self):
        dabs = self.passes["rock"]["strokes"]
        self.assertGreater(len({s["pressure"] for s in dabs}), 1)
        self.assertGreater(max(s["angle"] for s in dabs) - min(s["angle"] for s in dabs), 30)

    def test_a_line_is_one_stroke_along_it(self):
        (s,) = self.passes["mast"]["strokes"]
        self.assertEqual((s["path"][0], s["path"][-1], s["end"]), ([100, 100], [100, 300], "taper"))


if __name__ == "__main__":
    unittest.main()

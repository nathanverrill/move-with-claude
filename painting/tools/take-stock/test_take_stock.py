"""A point seen in any view maps back to the same place in the painting; notes group by place.
    docker compose run --rm preview python3 -m unittest discover -s tools/take-stock"""

import unittest

from PIL import Image

import take_stock
import views
import when


class ViewsMapBack(unittest.TestCase):
    def test_a_mark_maps_back_from_every_view(self):
        img = Image.new("RGB", (600, 450), "white")
        img.paste((255, 0, 0), (174, 84, 186, 96))           # a red mark centred at (0.30, 0.20)
        found = []
        for name in views.VIEWS:
            v = views.VIEWS[name](img, take_stock.TILT)
            px = [(x, y) for x in range(v.width) for y in range(v.height)
                  if (lambda c: c[0] > 200 and c[1] < 120 and c[2] < 120)(v.getpixel((x, y)))]
            if not px:                                        # too small or too blurred to find exactly
                continue
            fx = (sum(p[0] for p in px) / len(px) + 0.5) / v.width
            fy = (sum(p[1] for p in px) / len(px) + 0.5) / v.height
            x, y = take_stock.to_painting(name, fx, fy, img.size, v.size)
            self.assertAlmostEqual(x, 0.30, delta=0.01, msg=name)
            self.assertAlmostEqual(y, 0.20, delta=0.01, msg=name)
            found.append(name)
        self.assertTrue({"fresh", "tilt", "flip"} <= set(found), found)

    def test_when_pauses_at_each_completed_intention(self):
        doc = {"passes": [{"id": "p1", "name": "sky", "strokes": [{"id": "p1.1"}] * 900},
                          {"id": "p2", "name": "trunk", "check": "its shape", "strokes": [{"id": "p2.1"}] * 10}]}
        execution = {"strokes": [], "failures": [{"stroke": "p2.1", "kind": "tracking"}]}
        found = when.pauses(doc, execution)
        self.assertEqual([(p["after"], p["intent"], p["check"]) for p in found], [(900, "sky", ""), (910, "trunk", "its shape")])
        self.assertIn("went_wrong", found[1])

    def test_ways_of_looking_come_from_the_skill(self):
        w = take_stock.ways()
        self.assertEqual(list(w), ["fresh", "tilt", "blur", "flip", "far", "slop"])
        self.assertEqual(w["fresh"], ("fresh", ""))
        self.assertEqual(w["slop"][0], "fresh")
        self.assertIn("AI", w["slop"][1])
        self.assertTrue({how for how, _ in w.values()} <= set(views.VIEWS))

    def test_notes_group_by_place(self):
        notes = [{"view": "fresh", "kind": "issue", "what": "a", "x": 0.3, "y": 0.3},
                 {"view": "flip", "kind": "issue", "what": "b", "x": 0.33, "y": 0.31},
                 {"view": "blur", "kind": "issue", "what": "c", "x": 0.8, "y": 0.8},
                 {"view": "tilt", "kind": "strength", "what": "d", "x": 0.3, "y": 0.3}]
        g = take_stock.group(notes)
        self.assertEqual([x["views"] for x in g], [["flip", "fresh"], ["blur"], ["tilt"]])
        self.assertEqual([x["discovery"] for x in g], [False, True, True])


if __name__ == "__main__":
    unittest.main()

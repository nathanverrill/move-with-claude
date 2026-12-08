import unittest

from painter import motion, plan


class MotionTest(unittest.TestCase):
    def test_path(self):
        _, strokes = plan.parse("brush #000 4\nstroke 10 10 50 10\ndab 20 20\nbrush #fff 40\nwash 0 0 100 60", 600, 450)
        wells = motion.palette(strokes)
        self.assertEqual([w["color"] for w in wells], ["#000000", "#ffffff"])
        self.assertNotEqual((wells[0]["x"], wells[0]["y"]), (wells[1]["x"], wells[1]["y"]))
        moves = motion.path(strokes, wells)
        self.assertEqual(moves[0], {"t": 0, "x": motion.HOME[0], "y": motion.HOME[1], "z": motion.LIFT})
        # each colour is dipped in its own well: the brush goes down there, then lifts with the new paint
        for w in wells:
            i = next(i for i, m in enumerate(moves) if m.get("brush", {}).get("color") == w["color"])
            self.assertEqual((moves[i - 1]["x"], moves[i - 1]["y"], moves[i - 1]["z"]), (w["x"], w["y"], 0))
        self.assertTrue(all(b["t"] >= a["t"] for a, b in zip(moves, moves[1:])))
        # two dips, one per colour, and the brush is named after each
        self.assertEqual([m["brush"]["color"] for m in moves if "brush" in m], ["#000000", "#ffffff"])
        # the stroke is painted at z = 0 from its first point to its last
        touching = [(m["x"], m["y"]) for m in moves if m["z"] == 0]
        self.assertIn((10, 10), touching)
        self.assertIn((50, 10), touching)
        # the wash covers its rectangle in rows from top to bottom edge
        rows = sorted({m["y"] for m in moves if m["z"] == 0 and m["x"] in (0, 100)})
        self.assertEqual((rows[0], rows[-1]), (12, 48))

    def test_tracks(self):
        self.assertEqual(motion.tracks({"kind": "dab", "pts": [[10, 10]], "size": 10}), [[[5.5, 10], [14.5, 10]]])


if __name__ == "__main__":
    unittest.main()

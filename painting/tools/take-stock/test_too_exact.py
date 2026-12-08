"""Too exact finds the signs of a mechanically described painting, and stays quiet for a varied one.
Run from painting/: docker compose run --rm planner python -m unittest tools/take-stock/test_too_exact.py"""

import random
import unittest

from too_exact import too_exact


def painting(varied):
    rng = random.Random(1)
    strokes = []
    for i in range(40):
        x, y = (i % 8) * 10, (i // 8) * 10                     # on a grid
        if varied:
            x, y = x + rng.uniform(-4, 4) + 0.37, y + rng.uniform(-4, 4) + 0.21
        n = 12 + rng.uniform(-6, 6) if varied else 12
        bend, rise = (rng.uniform(-3, 3), rng.uniform(-4, 4)) if varied else (0, 0)
        strokes.append({"id": f"s{i}", "type": "stroke", "paint": "a", "brush": f"b{i % 3}" if varied else "b0",
                        "path": [[x, y], [x + n / 2, y + bend], [x + n, y + rise]],
                        "opacity": round(rng.uniform(0.6, 1), 2) if varied else 0.8,
                        **({"pressure": rng.choice(["light", "medium", "heavy"]), "end": rng.choice(["lift", "taper"])}
                           if varied else {})})
    return {"passes": [{"id": "p1", "name": "leaves", **({"freedom": "loose"} if varied else {}), "strokes": strokes}]}


class TooExactTest(unittest.TestCase):
    def test_a_mechanical_pass_is_caught_on_every_count(self):
        found = " ".join(too_exact(painting(False))["p1"])
        for sign in ("no freedom", "one handling", "one brush size", "same length", "one opacity",
                     "dead straight", "exactly level", "whole millimetres", "evenly spaced"):
            self.assertIn(sign, found)

    def test_a_varied_pass_reads_as_a_hand(self):
        self.assertEqual(too_exact(painting(True)), {})


if __name__ == "__main__":
    unittest.main()

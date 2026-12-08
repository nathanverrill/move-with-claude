"""Realizing keeps the intention: same seed, same painting; freedom bounds how far a stroke moves.
Run from painting/: docker compose run --rm planner python -m unittest discover -s tools/realize"""

import json
import math
import unittest
from pathlib import Path

from realize import FREEDOM, realize

SQUIRREL = Path(__file__).resolve().parents[2] / "baseline/squirrel/squirrel.pal.json"


class RealizeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(SQUIRREL.read_text())

    def free(self, word):
        return {**self.doc, "passes": [{**p, "freedom": word} for p in self.doc["passes"]]}

    def test_without_freedom_it_is_painted_exactly(self):
        self.assertEqual(realize(self.doc, 1), self.doc)

    def test_same_seed_same_painting_another_seed_another(self):
        self.assertEqual(realize(self.free("some"), 1), realize(self.free("some"), 1))
        self.assertNotEqual(realize(self.free("some"), 1), realize(self.free("some"), 2))

    def test_strokes_keep_their_ids_and_order_and_stay_within_freedom(self):
        for word in FREEDOM:
            out = realize(self.free(word), 3)
            limit = FREEDOM[word]["place"]
            for p, q in zip(self.doc["passes"], out["passes"]):
                self.assertNotIn("freedom", q)
                self.assertEqual([s["id"] for s in p["strokes"]], [s["id"] for s in q["strokes"]])
                for s, t in zip(p["strokes"], q["strokes"]):
                    if s["type"] == "stroke":                     # every point moves at most the place limit
                        for u, v in zip(s["path"], t["path"]):
                            self.assertLessEqual(math.dist(u, v), limit * math.sqrt(2) + 0.02)

    def test_loose_moves_more_than_tight(self):
        def moved(word):
            out = realize(self.free(word), 4)
            return sum(math.dist(s["path"][0], t["path"][0]) for p, q in zip(self.doc["passes"], out["passes"])
                       for s, t in zip(p["strokes"], q["strokes"]) if s["type"] == "stroke")
        self.assertLess(moved("tight"), moved("some"))
        self.assertLess(moved("some"), moved("loose"))


if __name__ == "__main__":
    unittest.main()

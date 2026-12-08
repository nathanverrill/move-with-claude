import unittest

from painter import plan


class ColorTest(unittest.TestCase):
    def test_names_hex_and_mixes(self):
        self.assertEqual(plan.color("ultramarine"), plan.PALETTE["ultramarine"])
        self.assertEqual(plan.color("#ABC"), "#aabbcc")
        self.assertEqual(plan.color("#000000/#ffffff"), "#808080")
        self.assertEqual(plan.color("#000000/#ffffff:0.25"), "#404040")

    def test_unknown_colour(self):
        with self.assertRaises(ValueError):
            plan.color("chartreuse-ish")


class ParseTest(unittest.TestCase):
    def test_a_pass(self):
        name, strokes = plan.parse("""
            # sky
            brush cerulean 30 0.8 flat
            wash 0 0 600 180
            # a comment
            brush titanium-white 6 dry
            stroke 10 10 100 20 200 15
            dab 50 50 60 52
        """, 600, 450)
        self.assertEqual(name, "sky")
        self.assertEqual([s["kind"] for s in strokes], ["wash", "stroke", "dab", "dab"])
        self.assertEqual(strokes[0]["brush"], "flat")
        self.assertEqual(strokes[1]["brush"], "dry")
        self.assertEqual(strokes[1]["opacity"], 0.9)
        self.assertEqual(strokes[1]["pts"], [[10, 10], [100, 20], [200, 15]])

    def test_problems_are_listed_by_line(self):
        with self.assertRaises(plan.PlanError) as e:
            plan.parse("stroke 0 0 1 1\nbrush nope 3\nbrush red 3\nbrush #f00 3\nstroke 1 2 3\nsmear 1 1\nstroke 0 0 900 0", 600, 450)
        problems = e.exception.problems
        self.assertTrue(problems[0].startswith("line 1: stroke before any brush"))
        self.assertTrue(any(p.startswith("line 2:") and "unknown colour" in p for p in problems))
        self.assertTrue(any(p.startswith("line 5:") for p in problems))
        self.assertTrue(any(p.startswith("line 6:") and "smear" in p for p in problems))
        self.assertTrue(any(p.startswith("line 7:") and "off the" in p for p in problems))

    def test_off_the_edge_within_margin_is_fine(self):
        _, strokes = plan.parse("brush #000 5\nstroke -20 10 620 10", 600, 450)
        self.assertEqual(len(strokes), 1)

    def test_empty_plan(self):
        with self.assertRaises(plan.PlanError):
            plan.parse("# nothing\n", 600, 450)


if __name__ == "__main__":
    unittest.main()

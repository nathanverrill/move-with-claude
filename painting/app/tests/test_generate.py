import tempfile
import unittest
from pathlib import Path

from painter import plan
from painter.generate import Generator, band, ellipse, minus, scale, stroke, union


class GenerateTest(unittest.TestCase):
    def test_touches_are_seeded_inside_the_area_and_valid(self):
        area = minus(ellipse(300, 200, 100, 60), ellipse(300, 200, 30, 30))
        a = Generator(7).touches(["cadmium-yellow", "rose/violet:0.3"], 50, area, 5, length=(6, 12))
        b = Generator(7).touches(["cadmium-yellow", "rose/violet:0.3"], 50, area, 5, length=(6, 12))
        self.assertEqual(a, b)
        self.assertEqual(sum(l.startswith("stroke") for l in a), 100)
        _, strokes = plan.parse("\n".join(a), 600, 450)
        for s in strokes:
            x, y = s["pts"][1]
            self.assertTrue(ellipse(300, 200, 102, 62)(x, y) and not ellipse(300, 200, 28, 28)(x, y))

    def test_areas(self):
        self.assertTrue(union(band(0, 10), band(20, 30))(5, 25))
        self.assertFalse(union(band(0, 10), band(20, 30))(5, 15))

    def test_write_and_scale(self):
        out = Path(tempfile.mkdtemp())
        g = Generator(1, out=out / "plans")
        path = g.write("p1", "sky", ["brush #000 4", stroke([(0, 0), (10, 5)])])
        self.assertEqual(path.read_text(), "# sky\nbrush #000 4\nstroke 0.0 0.0 10.0 5.0\n")
        self.assertEqual(scale(["brush #000 4 0.5", "dab 10 10", "stroke 0 0 20 10"], 10, 10, 2),
                         ["brush #000 8.0 0.5", "dab 10.0 10.0", "stroke -10.0 -10.0 30.0 10.0"])


if __name__ == "__main__":
    unittest.main()

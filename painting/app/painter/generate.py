"""Building blocks for stroke-plan generators: scripts that write a painting's passes.

A painting lives in painting/paintings/<date>-<name>/: its generate.py, the plans it
writes into plans/, and the finished canvas. A generator imports this module:

    from painter.generate import Generator, ellipse, stroke
    g = Generator(seed=1872, width=600, height=450, out=Path(__file__).parent / "plans")
    lines = ["brush cerulean 60 0.9 flat", "wash 0 0 600 200"]
    lines += g.touches(["cadmium-yellow", "yellow-ochre"], 120, ellipse(300, 100, 120, 70), 5, length=(6, 12))
    g.write("p1", "sky", lines)

Everything is seeded, so a generator writes the same plans every time.
"""

import math
import random
from pathlib import Path


class Generator:
    def __init__(self, seed, width=600, height=450, out=None):
        self.rng = random.Random(seed)
        self.width, self.height = width, height
        self.out = Path(out) if out else None

    def touches(self, colors, n, area, size, opacity=0.85, kind="round", angle=None, length=(4, 10), weight=None):
        """Broken colour: n short strokes per colour inside area(x, y) -> bool, each colour
        its own brush line. angle (radians, 0 is horizontal) sets their direction, give or
        take a little; weight(x, y) -> 0..1 thins them out where it is low."""
        R, lines = self.rng, []
        for c in colors:
            lines.append(f"brush {c} {size} {opacity} {kind}")
            k = tries = 0
            while k < n and tries < n * 40:
                tries += 1
                x, y = R.uniform(-10, self.width + 10), R.uniform(-10, self.height + 10)
                if not area(x, y):
                    continue
                if weight and R.random() > weight(x, y):
                    continue
                a = (angle if angle is not None else R.uniform(0, math.pi)) + R.uniform(-0.5, 0.5)
                L = R.uniform(*length)
                dx, dy = math.cos(a) * L / 2, math.sin(a) * L / 2
                lines.append(f"stroke {x - dx:.1f} {y - dy:.1f} {x + R.uniform(-1, 1):.1f} "
                             f"{y + R.uniform(-1, 1):.1f} {x + dx:.1f} {y + dy:.1f}")
                k += 1
        return lines

    def write(self, name, title, lines):
        """Write one pass as out/<name>, '# title' first. Returns its path."""
        self.out.mkdir(parents=True, exist_ok=True)
        path = self.out / name
        path.write_text(f"# {title}\n" + "\n".join(lines) + "\n")
        return path


# areas: functions (x, y) -> bool

def ellipse(cx, cy, rx, ry):
    return lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1


def band(y1, y2):
    return lambda x, y: y1 < y < y2


def union(*areas):
    return lambda x, y: any(a(x, y) for a in areas)


def minus(area, *holes):
    return lambda x, y: area(x, y) and not any(h(x, y) for h in holes)


# lines

def stroke(points):
    """A stroke line through [(x, y), ...]."""
    return "stroke " + " ".join(f"{x:.1f} {y:.1f}" for x, y in points)


def scale(lines, cx, cy, k, size_k=None):
    """Scale a plan's strokes and dabs about (cx, cy) by k, and brush sizes by size_k (default k)."""
    out = []
    for line in lines:
        w = line.split()
        if w and w[0] in ("stroke", "dab"):
            v = [float(n) for n in w[1:]]
            v = [cx + (n - cx) * k if i % 2 == 0 else cy + (n - cy) * k for i, n in enumerate(v)]
            line = w[0] + " " + " ".join(f"{n:.1f}" for n in v)
        elif w and w[0] == "brush" and len(w) > 2:
            w[2] = f"{float(w[2]) * (size_k or k):.1f}"
            line = " ".join(w)
        out.append(line)
    return out

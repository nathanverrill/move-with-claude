"""Compare two renders of a painting: a side-by-side image and how far apart they are.

    docker compose run --rm preview python3 tools/preview/compare.py <a.png> <b.png> <side-by-side.png>

It reports the mean difference per pixel (0-255, averaged over the colour channels) at full size,
and again at 40 x 30 pixels: the painting seen from across a room, where brushwork no longer shows
but composition, colour and value do.

A sanity check, not a score: neither render is the truth (v1's was an earlier software guess at
paint), so it says the same painting came through intact (no missing pass, wrong colour or misplaced
strokes show as a jump), not that one looks more like paint. Don't tune toward it.
"""

import sys

import numpy as np
from PIL import Image


def difference(a, b, size=None):
    if size:
        a, b = a.resize(size, Image.LANCZOS), b.resize(size, Image.LANCZOS)
    return float(np.abs(np.asarray(a, float) - np.asarray(b, float)).mean())


if __name__ == "__main__":
    pa, pb, out = sys.argv[1:4]
    a, b = Image.open(pa).convert("RGB"), Image.open(pb).convert("RGB")
    b = b.resize(a.size, Image.LANCZOS) if b.size != a.size else b
    gap = 24
    side = Image.new("RGB", (a.width * 2 + gap, a.height), "white")
    side.paste(a, (0, 0))
    side.paste(b, (a.width + gap, 0))
    side.save(out)
    print(f"Mean difference per pixel, 0-255: {difference(a, b):.1f} at {a.width} x {a.height}, "
          f"{difference(a, b, (40, 30)):.1f} at 40 x 30 (seen from across a room).")
    for name, im in ((pa, a), (pb, b)):
        print(f"  mean colour of {name}: " + " ".join(f"{v:.0f}" for v in np.asarray(im, float).mean(axis=(0, 1))))
    print(f"Side by side: {out}")

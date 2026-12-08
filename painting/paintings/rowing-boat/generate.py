"""'Red rowing boat under a willow, misty autumn morning', in Monet's manner, written as PAL 1.3.

    python3 generate.py [out.pal.json] [--upto N]

One function per intention (one pass each), big to small. --upto N writes only the first N passes,
so the painting can be looked at one intention at a time. Each pass has its own seeded random, so
adding a pass never changes the ones before it. Palette: Monet's late list (lead white as
titanium white, cadmium yellow, vermilion, madder as alizarin, cobalt blue, ultramarine, viridian,
cobalt violet), two or three pigments a paint, no black and no earths.
"""
import json
import math
import random
import sys
from pathlib import Path

W, H = 600, 450
paints, brushes, passes = {}, {}, []


def paint(recipe, color):
    """recipe 'cobalt-blue .2 titanium-white .8' -> its paint ID, registered once."""
    words = recipe.split()
    parts = [{"pigment": p, "parts": float(v)} for p, v in zip(words[::2], words[1::2])]
    pid = "+".join(f"{p['pigment']}:{p['parts']:g}" for p in parts)
    paints.setdefault(pid, {"color": color, "recipe": parts})
    return pid


def brush(shape, size):
    bid = f"{shape}-{size:g}"
    brushes.setdefault(bid, {"shape": shape, "size": size})
    return bid


class Pass:
    def __init__(self, name, check, freedom):
        self.id = f"p{len(passes) + 1}"
        self.rng = random.Random(f"rowing-boat {self.id}")
        self.doc = {"id": self.id, "name": name, "check": check, "freedom": freedom, "strokes": []}
        passes.append(self.doc)

    def add(self, kind, p, size, opacity=0.85, shape="round", technique="normal", **geo):
        s = {"id": f"{self.id}.{len(self.doc['strokes']) + 1}", "type": kind, "paint": p,
             "brush": brush(shape, size), "opacity": opacity}
        if technique != "normal":
            s["technique"] = technique
        s.update(geo)
        self.doc["strokes"].append(s)

    def fill(self, p, x, y, w, h, opacity=0.9, technique="normal"):
        self.add("fill", p, 70, opacity, "flat", technique, area={"x": x, "y": y, "width": w, "height": h})

    def line(self, p, size, pts, opacity=0.85, technique="normal", shape="round"):
        self.add("stroke", p, size, opacity, shape, technique, path=[[round(x, 1), round(y, 1)] for x, y in pts])

    def touches(self, p, n, area, size, opacity=0.8, angle=None, length=(6, 14), weight=None, technique="normal"):
        """n short touches of one paint inside area(x, y), along angle (radians) give or take a little."""
        R, k, tries = self.rng, 0, 0
        while k < n and tries < n * 60:
            tries += 1
            x, y = R.uniform(-8, W + 8), R.uniform(-8, H + 8)
            if not area(x, y) or (weight and R.random() > weight(x, y)):
                continue
            a = (angle if angle is not None else R.uniform(0, math.pi)) + R.uniform(-0.25, 0.25)
            L = R.uniform(*length) / 2
            self.line(p, size, [(x - math.cos(a) * L, y - math.sin(a) * L), (x + R.uniform(-1, 1), y + R.uniform(-1, 1)),
                                (x + math.cos(a) * L, y + math.sin(a) * L)], opacity, technique)
            k += 1


# ---- the scene ------------------------------------------------------------------------------
SUN = (140, 95)                       # small orange disc in the mist, upper left
FAR = 205                             # the far bank's waterline


def far_top(x):                       # the ragged top of the far bank's trees, dissolving in mist
    return 165 + 9 * math.sin(x / 41) + 6 * math.sin(x / 13 + 1)


def bank_top(x):                      # the near bank, rising to the lower right
    return 450 - max(0, x - 400) * 0.55 + 4 * math.sin(x / 17)


def in_bank(x, y):
    return x > 395 and y > bank_top(x)


def trunk_x(y):                       # the willow's trunk leans left as it rises
    return 515 + (y - 360) * 0.18


def in_canopy(x, y):                  # a dome off the top right
    return ((x - 500) / 190) ** 2 + ((y + 10) / 150) ** 2 < 1


def curtain_bottom(x):                # where the hanging fronds end, lower toward the trunk
    return 250 + 40 * math.sin(min(1, max(0, (x - 320) / 180)) * math.pi / 2)


# the boat, side on, bow to the right toward the trunk: its gunwale amidships and its waterline
STERN, BOW, GUN, WL = 215, 380, 298, 317


# ---- the intentions ---------------------------------------------------------------------------
def p_envelope():
    p = Pass("one misty light: sky, far bank and water",
             "the whole canvas covered in a narrow, high field of one pearly light; sky, a far bank "
             "a step off the sky, and still water read as three bands, with warmth near the sun", "loose")
    sky = paint("titanium-white .8 cobalt-blue .12 cobalt-violet .08", "#d3d4de")
    pink = paint("titanium-white .8 vermilion .1 cadmium-yellow .1", "#ecd0c3")
    farb = paint("titanium-white .65 cobalt-violet .2 cobalt-blue .15", "#b9b2c6")
    water = paint("titanium-white .75 cobalt-blue .15 cobalt-violet .1", "#c9cbd8")
    deep = paint("cobalt-blue .45 cobalt-violet .3 titanium-white .25", "#7e82ad")
    p.fill(sky, -20, -20, W + 40, FAR + 25, 0.95)            # fills run off the edges: loose moves them
    p.fill(water, -20, FAR, W + 40, H - FAR + 20, 0.95)
    for y, o in [(300, 0.3), (350, 0.35), (400, 0.4)]:      # the near water deepens in soft steps
        p.fill(deep, -20, y, W + 40, H - y + 20, o, "glaze")
    for x, y, w in [(-40, 90, 360), (40, 130, 260), (60, 55, 200)]:  # warmth round the sun, no edges
        p.line(pink, 110, [(x, y), (x + w / 2, y - 6), (x + w, y)], 0.5, "glaze")
    p.line(pink, 80, [(-20, 240), (150, 236), (320, 240)], 0.45, "glaze")  # and its glow on the water
    for x in range(-10, W + 20, 12):  # the far bank: soft upright touches from its ragged top
        p.line(farb, 14, [(x, far_top(x) + 4), (x + 2, FAR)], 0.35, shape="flat")
    cream = paint("titanium-white .85 cadmium-yellow .1 vermilion .05", "#f0e2cc")
    blue = paint("titanium-white .75 cobalt-blue .25", "#c3cee3")
    lilac = paint("titanium-white .7 cobalt-violet .2 vermilion .1", "#d7c3cf")
    near_sun = lambda x, y: max(0.15, 1 - math.hypot(x - SUN[0], y - SUN[1]) / 260)
    p.touches(cream, 120, lambda x, y: y < FAR - 30, 7, 0.45, 0.05, (14, 30), near_sun)
    p.touches(blue, 110, lambda x, y: y < FAR - 30, 7, 0.4, 0.05, (14, 30), lambda x, y: 1 - near_sun(x, y))
    p.touches(lilac, 90, lambda x, y: y < FAR, 7, 0.35, 0.05, (14, 30))
    p.touches(farb, 90, lambda x, y: far_top(x) - 8 < y < FAR, 6, 0.45, math.pi / 2, (8, 16))
    p.touches(blue, 140, lambda x, y: y > FAR + 4, 6, 0.45, 0.0, (16, 34))
    p.touches(lilac, 120, lambda x, y: y > FAR + 4, 6, 0.4, 0.0, (16, 34))
    p.touches(cream, 70, lambda x, y: FAR + 4 < y < 330, 6, 0.4, 0.0, (16, 34), lambda x, y: 1 - abs(x - SUN[0]) / 300)


def p_seams():
    p = Pass("melt the seams: the water's steps and the far bank's waterline",
             "no straight hard edge in the water or under the far bank; the water deepens toward us "
             "without steps, and its touches grow larger toward the viewer", "loose")
    farb = paint("titanium-white .65 cobalt-violet .2 cobalt-blue .15", "#b9b2c6")
    water = paint("titanium-white .75 cobalt-blue .15 cobalt-violet .1", "#c9cbd8")
    mid = paint("titanium-white .7 cobalt-blue .18 cobalt-violet .12", "#bfc1d4")
    low = paint("titanium-white .6 cobalt-blue .25 cobalt-violet .15", "#adb0ca")
    deep = paint("cobalt-blue .45 cobalt-violet .3 titanium-white .25", "#7e82ad")
    p.touches(farb, 70, lambda x, y: FAR - 8 < y < FAR + 18, 8, 0.4, math.pi / 2, (12, 26))  # the bank's own reflection
    p.touches(water, 50, lambda x, y: FAR - 2 < y < FAR + 12, 8, 0.45, 0.0, (20, 40))
    for y0, a, b in [(300, water, mid), (350, mid, low), (400, low, deep)]:
        p.touches(a, 45, lambda x, y, y0=y0: abs(y - y0) < 16, 11, 0.5, 0.0, (25, 50))
        p.touches(b, 45, lambda x, y, y0=y0: abs(y - y0) < 16, 11, 0.45, 0.0, (25, 50))
    p.touches(low, 50, lambda x, y: y > 380, 14, 0.4, 0.0, (40, 70))  # larger, flatter touches near us


def p_masses():
    p = Pass("the big masses: the willow and the near bank",
             "the willow reads as one soft hanging mass at the right, darker and nearer than the mist, "
             "its trunk rooted in a near bank that rises to the lower right; no hard outline", "some")
    shade = paint("viridian .2 cobalt-violet .25 titanium-white .55", "#878a9e")
    deep = paint("ultramarine .35 viridian .3 alizarin .35", "#5e5f80")
    olive = paint("cadmium-yellow .25 viridian .1 cobalt-violet .05 titanium-white .6", "#b3aa8a")
    rose = paint("titanium-white .6 vermilion .2 cobalt-violet .2", "#c99a98")
    p.line(deep, 24, [(trunk_x(y) + 3 * math.sin(y / 50), y) for y in range(390, 30, -45)], 0.75)
    p.line(rose, 5, [(trunk_x(y) - 10 + 3 * math.sin(y / 50), y) for y in range(370, 90, -45)], 0.45)
    p.touches(shade, 220, in_canopy, 10, 0.5, math.pi / 2, (18, 36))
    p.touches(deep, 80, lambda x, y: in_canopy(x, y) and x > 440, 10, 0.4, math.pi / 2, (18, 36))
    p.touches(olive, 120, lambda x, y: in_canopy(x, y) and y < 100, 9, 0.4, math.pi / 2, (16, 30))
    R = p.rng
    for i in range(110):                                       # the hanging curtain: fronds fall from the crown
        x = R.uniform(300, 625)                                # and bow out; fewer and shorter at the left edge
        if x < 360 and R.random() > (x - 300) / 60:
            continue
        top = max(-10, -10 + 150 * math.sqrt(max(0, 1 - ((x - 500) / 190) ** 2)) - R.uniform(10, 60))
        b = curtain_bottom(x) + R.uniform(-30, 8) - max(0, 360 - x) * 0.8
        c = deep if x > 470 and R.random() < 0.45 else shade
        p.line(c, R.choice([5, 6, 8]), [(x + 8, top), (x + 4, (top + b) / 2), (x - 5, b)], 0.45)
    gold = paint("cadmium-yellow .2 cobalt-violet .12 titanium-white .68", "#cdbd9c")
    violet = paint("cobalt-violet .3 cobalt-blue .15 titanium-white .55", "#9d8fb5")
    for y in range(int(bank_top(625)) - 6, 470, 9):           # the near bank, laid in across
        x0 = 400 + (450 - y) / 0.55
        p.line(violet if y < bank_top(625) + 25 or R.random() < 0.35 else gold, 14, [(x0 + 4, y), (630, y - 2)], 0.6)
    p.touches(gold, 70, in_bank, 7, 0.55, -1.3, (8, 16))
    p.touches(rose, 40, in_bank, 7, 0.45, -1.3, (8, 16))
    p.touches(violet, 50, lambda x, y: in_bank(x, y) and y < bank_top(x) + 18, 8, 0.7, 0.0, (12, 22))


def p_structure():
    p = Pass("hold the willow up, let its fronds trail, quiet the bank",
             "limbs from the trunk carry the hanging mass; the frond ends trail out at many lengths; "
             "the near bank sits in the same misty light as the rest, warm but not loud", "some")
    deep = paint("ultramarine .35 viridian .3 alizarin .35", "#5e5f80")
    shade = paint("viridian .2 cobalt-violet .25 titanium-white .55", "#878a9e")
    for limb in [[(trunk_x(230), 230), (470, 130), (420, 60), (360, 20)],
                 [(trunk_x(180), 180), (505, 110), (480, 40), (470, -10)],
                 [(trunk_x(200), 200), (580, 130), (610, 80)]]:
        p.line(deep, 9, limb, 0.6)
        p.line(deep, 4, limb[1:] + [(limb[-1][0] - 15, limb[-1][1] + 30)], 0.45)
    R = p.rng
    for i in range(90):                                        # thin trailing tips at many lengths
        x = R.uniform(330, 620)
        b = curtain_bottom(x) - max(0, 360 - x) * 0.8 - R.uniform(0, 35)
        p.line(shade if R.random() < 0.6 else deep, R.choice([2, 3, 3]), [(x + 1, b - 25), (x - 2, b + R.uniform(5, 40))], 0.4)
    lilac = paint("titanium-white .7 cobalt-violet .2 vermilion .1", "#d7c3cf")
    blue = paint("titanium-white .75 cobalt-blue .25", "#c3cee3")
    for y in range(340, 470, 25):                              # the mist laid over the bank
        p.line(lilac, 30, [(400 + (450 - y) / 0.55, y + 4), (630, y - 4)], 0.5, "glaze")
    p.touches(lilac, 60, in_bank, 8, 0.5, -0.2, (12, 22))
    p.touches(blue, 40, in_bank, 8, 0.45, -0.2, (12, 22))


def p_fronds():
    p = Pass("the willow's autumn gold: fronds falling in clumps",
             "the curtain reads as soft drooping foliage, not bars: curved fronds of many lengths, "
             "grouped in clumps, gold where the misty light reaches them (the left and the top), "
             "falling across the limbs so they sit inside the tree", "loose")
    gold = paint("cadmium-yellow .3 vermilion .05 titanium-white .65", "#dcc387")
    sage = paint("cadmium-yellow .25 viridian .1 titanium-white .65", "#c4c391")
    rosy = paint("titanium-white .65 vermilion .15 cadmium-yellow .2", "#e0b59c")
    shade = paint("viridian .2 cobalt-violet .25 titanium-white .55", "#878a9e")
    deep = paint("ultramarine .35 viridian .3 alizarin .35", "#5e5f80")
    R = p.rng
    for c in range(26):
        cx, sway = R.uniform(330, 625), R.uniform(-14, 10)
        for k in range(R.randint(7, 12)):
            x = cx + R.gauss(0, 9)
            top = max(-10, -10 + 150 * math.sqrt(max(0, 1 - ((x - 500) / 190) ** 2)) - R.uniform(20, 90))
            b = curtain_bottom(x) - max(0, 360 - x) * 0.8 + R.uniform(-70, 20)
            if b - top < 40:
                continue
            lit = max(0.1, 1 - (x - 330) / 330 - (top + b) / 2 / 900)
            col = R.choices([gold, sage, rosy, shade, deep], [3 * lit, 2 * lit, lit, 1.2, 0.5 * (1 - lit)])[0]
            p.line(col, R.choice([3, 4, 4, 5]), [(x, top), (x + sway * 0.2, top + (b - top) * 0.5),
                                                 (x + sway * 0.7, b - 12), (x + sway, b)], 0.6)
    p.touches(gold, 60, lambda x, y: in_canopy(x, y) and x < 520, 6, 0.6, math.pi / 2, (8, 16))
    p.touches(rosy, 30, lambda x, y: in_canopy(x, y), 6, 0.5, math.pi / 2, (8, 16))


def p_air_in_willow():
    p = Pass("air through the willow: sky holes, a joined trunk, no stray marks",
             "the trunk runs up into the crown, half hidden by fronds; mist shows through gaps between "
             "the clumps and swallows the frond ends at many heights; no lone pole or stiff arc", "some")
    deep = paint("ultramarine .35 viridian .3 alizarin .35", "#5e5f80")
    mist = paint("titanium-white .8 cobalt-blue .12 cobalt-violet .08", "#d3d4de")
    water = paint("titanium-white .75 cobalt-blue .15 cobalt-violet .1", "#c9cbd8")
    olive = paint("cadmium-yellow .25 viridian .1 cobalt-violet .05 titanium-white .6", "#b3aa8a")
    gold = paint("cadmium-yellow .3 vermilion .05 titanium-white .65", "#dcc387")
    sage = paint("cadmium-yellow .25 viridian .1 titanium-white .65", "#c4c391")
    R = p.rng
    p.line(mist, 12, [(310, -10), (309, 120), (310, 230)], 0.9)          # paint out the stray strand
    p.line(deep, 16, [(trunk_x(y) + 3 * math.sin(y / 50), y) for y in range(300, 110, -45)], 0.45)
    for x in range(330, 625, 22):                                       # sky holes between the clumps
        if R.random() < 0.55:
            top = R.uniform(90, 200)
            p.line(mist if top < FAR else water, R.choice([5, 7, 9]), [(x + R.uniform(-5, 5), top), (x, top + R.uniform(30, 80))], 0.55)
    for i in range(45):                                                 # mist swallowing the ends unevenly
        x = R.uniform(330, 625)
        y = curtain_bottom(x) - R.uniform(-10, 55)
        p.line(water, R.choice([8, 12]), [(x - 10, y), (x + 10, y + R.uniform(-2, 2))], 0.5)
    p.touches(olive, 50, lambda x, y: 340 < x < 520 and 0 < y < 70, 7, 0.6, math.pi / 2, (10, 20))  # over the arc
    p.touches(gold, 40, lambda x, y: 340 < x < 520 and 0 < y < 70, 5, 0.6, math.pi / 2, (10, 20))
    p.touches(sage, 40, lambda x, y: 470 < x < 560 and 100 < y < 260, 4, 0.5, math.pi / 2, (14, 30))  # fronds across the trunk


def p_willow_held():
    p = Pass("the trunk carries the crown; the willow's edge opens into the mist",
             "the trunk reads unbroken from the bank up into the crown; outer branches arch out past the "
             "willow's left edge and fall, so no straight seam splits the canvas", "some")
    deep = paint("ultramarine .35 viridian .3 alizarin .35", "#5e5f80")
    shade = paint("viridian .2 cobalt-violet .25 titanium-white .55", "#878a9e")
    gold = paint("cadmium-yellow .3 vermilion .05 titanium-white .65", "#dcc387")
    sage = paint("cadmium-yellow .25 viridian .1 titanium-white .65", "#c4c391")
    pink = paint("titanium-white .8 vermilion .1 cadmium-yellow .1", "#ecd0c3")
    lilac = paint("titanium-white .7 cobalt-violet .2 vermilion .1", "#d7c3cf")
    R = p.rng
    p.touches(pink, 40, lambda x, y: 296 < x < 326 and y < 230, 7, 0.55, 0.05, (10, 20))   # cover the seam
    p.touches(lilac, 25, lambda x, y: 296 < x < 326 and y < 230, 7, 0.5, 0.05, (10, 20))
    p.line(deep, 20, [(trunk_x(y) + 3 * math.sin(y / 50), y) for y in range(330, 140, -38)], 0.75)
    p.line(deep, 10, [(trunk_x(160), 160), (500, 120), (470, 70)], 0.6)                     # the fork into the crown
    p.line(deep, 8, [(trunk_x(170), 170), (555, 125), (590, 90)], 0.55)
    for i in range(40):                                                                     # fronds across the trunk
        x = R.uniform(trunk_x(250) - 20, trunk_x(150) + 20)
        top = R.uniform(90, 200)
        p.line(R.choice([gold, sage, shade]), 4, [(x, top), (x - 2, top + R.uniform(40, 90))], 0.55)
    for i in range(18):                                                                     # outer branches arching out
        x0, top = R.uniform(335, 380), R.uniform(30, 140)
        out = R.uniform(20, 55)
        b = R.uniform(top + 90, 280)
        col = R.choices([gold, sage, shade], [3, 2, 2])[0]
        p.line(col, R.choice([3, 4]), [(x0, top), (x0 - out * 0.6, top - 8), (x0 - out, top + 25), (x0 - out - 3, b)], 0.55)


def p_boat():
    p = Pass("the red rowing boat, moored and sitting on the water",
             "a small red hull reads at once as a rowing boat seen from the bank: a long low wedge with "
             "its bow rising to the right, a sliver of its inside, an oar across it; vermilion softened "
             "by the mist, its shaded side madder and violet, sitting in the water, not on it", "some")
    red = paint("vermilion .6 titanium-white .3 alizarin .1", "#d0624a")
    madder = paint("alizarin .45 cobalt-violet .3 titanium-white .25", "#94445e")
    rim = paint("titanium-white .6 vermilion .25 cadmium-yellow .15", "#eeaa8a")
    inside = paint("cobalt-violet .4 ultramarine .2 titanium-white .4", "#7f73a0")
    worn = paint("titanium-white .5 vermilion .3 cobalt-violet .2", "#d68d8a")
    oar = paint("titanium-white .6 cadmium-yellow .25 vermilion .15", "#e6cb9e")
    deep = paint("ultramarine .35 viridian .3 alizarin .35", "#5e5f80")
    L = BOW - STERN
    T = [i / 12 for i in range(13)]
    near = lambda t: GUN + 2 - 8 * t ** 2                         # near gunwale, rising to the bow
    far = lambda t: near(t) - 10 * math.sin(math.pi * min(1, t * 1.05)) ** 0.8   # far gunwale: the inside as a lens
    keel = lambda t: near(t) + max(1.5, 17 * (1 - ((t - 0.42) / 0.62) ** 2))     # the bottom curves up at both ends
    X = lambda t: STERN + L * t
    between = lambda f, a, b: [(X(t), a(t) + (b(t) - a(t)) * f) for t in T]
    p.line(inside, 6, between(0.35, far, near)[1:-1], 0.85)                         # the inside
    p.line(inside, 4, between(0.75, far, near)[1:-1], 0.8)
    p.line(red, 3, [(X(t), far(t)) for t in T], 0.85)                              # the far gunwale
    for f, c, w in [(0.2, red, 6), (0.45, red, 7), (0.68, red, 6), (0.88, madder, 5)]:   # the hull side, row by row
        pts = between(f, near, keel)
        p.line(c, w, pts if f < 0.6 else pts[1:-1], 0.88)
    p.line(red, 4, [(X(0) + 1, near(0) - 1), (X(0) - 1, keel(0.05))], 0.85)           # the transom
    p.line(rim, 2.5, [(X(t), near(t) - 0.5) for t in T], 0.85)                       # the lit gunwale
    p.line(deep, 4, [(X(t), keel(t) + 1) for t in T[2:-2]], 0.55)                     # where it meets the water
    for t in (0.35, 0.62):                                                           # thwarts
        p.line(rim, 3, [(X(t), far(t) + 1), (X(t) + 2, near(t) - 1)], 0.7)
    p.line(oar, 3, [(X(0.05), far(0.05) - 4), (X(0.8), near(0.8) + 1)], 0.85)
    p.add("dab", oar, 7, 0.85, at=[X(0.8) + 6, near(0.8) + 2], angle=8)                  # the blade
    p.touches(worn, 8, lambda x, y: X(0.1) < x < X(0.8) and 302 < y < 310, 4, 0.6, 0.0, (5, 9))
    p.touches(madder, 5, lambda x, y: X(0.1) < x < X(0.8) and 304 < y < 312, 3, 0.5, 0.0, (5, 9))


def p_mirror():
    p = Pass("the mirror: the boat and the willow upside down in still water",
             "the water reads as a still mirror: the red boat doubled directly below its hull, softer; "
             "the willow's gold and violet-green as upright streaks under it, deepening toward us; "
             "each reflection broken by flat strokes of sky", "some")
    red = paint("vermilion .6 titanium-white .3 alizarin .1", "#d0624a")
    madder = paint("alizarin .45 cobalt-violet .3 titanium-white .25", "#94445e")
    gold = paint("cadmium-yellow .3 vermilion .05 titanium-white .65", "#dcc387")
    sage = paint("cadmium-yellow .25 viridian .1 titanium-white .65", "#c4c391")
    shade = paint("viridian .2 cobalt-violet .25 titanium-white .55", "#878a9e")
    deep = paint("ultramarine .35 viridian .3 alizarin .35", "#5e5f80")
    water = paint("titanium-white .75 cobalt-blue .15 cobalt-violet .1", "#c9cbd8")
    lilac = paint("titanium-white .7 cobalt-violet .2 vermilion .1", "#d7c3cf")
    R, L = p.rng, BOW - STERN
    under = lambda x, y: 300 < x < 600 and y > 340 and not in_bank(x, y)      # water under the willow
    for i in range(170):                                                       # the willow, upright and softer
        x = R.uniform(290, 600)
        y0 = R.uniform(340, 440)
        y1 = y0 + R.uniform(15, 45)
        if in_bank(x, y1 + 4) or (x < 330 and R.random() < 0.6):
            continue
        lit = max(0.1, 1 - (x - 300) / 300)
        c = R.choices([gold, sage, shade, deep], [2 * lit, 1.5 * lit, 1.5, 1.2])[0]
        p.line(c, R.choice([4, 5, 7]), [(x, y0), (x + R.uniform(-1, 1), y1)], 0.45)
    for x in range(STERN + 4, BOW - 6, 3):                                     # the boat, directly below its hull
        t = (x - STERN) / L
        hull = max(1.5, 17 * (1 - ((t - 0.42) / 0.62) ** 2))
        top = GUN + 2 - 8 * t ** 2 + hull - 1                                   # its keel line
        depth = 0.8 * (hull + 10 * math.sin(math.pi * t) ** 0.8) + R.uniform(-2, 3)
        p.line(red if R.random() < 0.7 else madder, 4, [(x, top), (x + R.uniform(-0.5, 0.5), top + max(3, depth))], 0.5)
    p.line(madder, 5, [(STERN + 15, WL + 2), (STERN + L * 0.5, WL + 3), (BOW - 25, WL)], 0.5)
    p.touches(water, 30, lambda x, y: STERN < x < BOW and WL + 3 < y < WL + 24, 3, 0.6, 0.0, (8, 18))  # sky breaking it
    p.touches(water, 120, under, 4, 0.5, 0.0, (14, 30))
    p.touches(lilac, 60, under, 4, 0.45, 0.0, (14, 30))
    p.touches(lilac, 90, lambda x, y: y > 360 and x < 300, 6, 0.4, 0.0, (20, 60))    # open water: longer flat strokes
    p.touches(water, 90, lambda x, y: y > 340 and x < 300, 6, 0.45, 0.0, (20, 60))


def p_boat_in_water():
    p = Pass("the boat sits in the water; the near water deepens",
             "a dark waterline and water lapping over the hull's lower edge seat the boat; its reflection "
             "fades and breaks downward; the water nearest us is deeper and darker than the far haze", "some")
    deep = paint("ultramarine .35 viridian .3 alizarin .35", "#5e5f80")
    dwater = paint("cobalt-blue .45 cobalt-violet .3 titanium-white .25", "#7e82ad")
    vgreen = paint("viridian .3 cobalt-violet .3 titanium-white .4", "#6f7f98")
    water = paint("titanium-white .75 cobalt-blue .15 cobalt-violet .1", "#c9cbd8")
    lilac = paint("titanium-white .7 cobalt-violet .2 vermilion .1", "#d7c3cf")
    R, L = p.rng, BOW - STERN
    keel = lambda x: GUN + 2 - 8 * ((x - STERN) / L) ** 2 + max(1.5, 17 * (1 - (((x - STERN) / L - 0.42) / 0.62) ** 2))
    p.line(deep, 3, [(x, keel(x) + 0.5) for x in range(STERN + 8, BOW - 18, 12)], 0.75)
    for i in range(16):                                                     # water lapping over the lower edge
        x = R.uniform(STERN + 10, BOW - 25)
        p.line(R.choice([water, lilac]), 3, [(x - 6, keel(x) - 1), (x + 6, keel(x) - 1.5)], 0.5)
    for i in range(45):                                                     # the reflection fades and breaks downward
        x = R.uniform(STERN, BOW - 10)
        y = keel(x) + 4 + R.random() ** 0.6 * 20
        p.line(R.choice([water, water, lilac]), R.choice([3, 4]), [(x - R.uniform(5, 12), y), (x + R.uniform(5, 12), y)], 0.6)
    for c in (dwater, vgreen, deep):                                        # the near water, deeper and varied
        n = 45 if c is not deep else 15
        p.touches(c, n, lambda x, y: y > 375 and x < 340, R.choice([5, 8, 11]), 0.4, 0.0, (12, 60))


def p_reflection_veiled():
    p = Pass("the boat's reflection fades into the water",
             "the reflection below the hull is softer and fainter than the boat, stretching lower in a "
             "few faint red streaks, so the boat sits in the water; the near darks lifted a little", "some")
    water = paint("titanium-white .75 cobalt-blue .15 cobalt-violet .1", "#c9cbd8")
    lilac = paint("titanium-white .7 cobalt-violet .2 vermilion .1", "#d7c3cf")
    red = paint("vermilion .6 titanium-white .3 alizarin .1", "#d0624a")
    R = p.rng
    for y in (WL + 4, WL + 10, WL + 16, WL + 22):                       # thin veils of water over the reflection
        p.line(water, 9, [(STERN - 6, y), ((STERN + BOW) / 2, y + 1), (BOW - 4, y - 2)], 0.8, "glaze")
        p.line(water, 9, [(STERN + 10, y + 3), (BOW - 20, y + 2)], 0.6, "glaze")
    for i in range(7):                                                  # a few faint streaks, lower down
        x = R.uniform(STERN + 25, BOW - 40)
        y = R.uniform(WL + 22, WL + 38)
        p.line(red, 3, [(x, y), (x + R.uniform(-0.5, 0.5), y + R.uniform(5, 12))], 0.3)
    for y in range(385, 460, 22):                                       # lift the heavy near darks
        p.line(lilac, 26, [(-20, y), (170, y + 3), (350, y - 2)], 0.7, "glaze")


def p_last_light():
    p = Pass("last light: the sun and its track, the mooring rope, touches that seat the solid things in the air",
             "a small orange sun no lighter than the mist, with a broken track toward us; the rope from "
             "bow to trunk; the trunk, the limb and the hull broken into touches of warm and cool, the "
             "boat seated by a broken dark waterline, the shore edge found; a few gold leaves on the water", "some")
    sun = paint("titanium-white .45 vermilion .3 cadmium-yellow .25", "#eaa478")
    track = paint("titanium-white .6 vermilion .2 cadmium-yellow .2", "#efbf9a")
    cream = paint("titanium-white .85 cadmium-yellow .1 vermilion .05", "#f0e2cc")
    rope = paint("titanium-white .55 cadmium-yellow .25 cobalt-violet .2", "#cbb498")
    deep = paint("ultramarine .35 viridian .3 alizarin .35", "#5e5f80")
    violet = paint("cobalt-violet .3 cobalt-blue .15 titanium-white .55", "#9d8fb5")
    rose = paint("titanium-white .6 vermilion .2 cobalt-violet .2", "#c99a98")
    blue = paint("cobalt-blue .4 titanium-white .45 cobalt-violet .15", "#8f9cc8")
    gold = paint("cadmium-yellow .3 vermilion .05 titanium-white .65", "#dcc387")
    sage = paint("cadmium-yellow .25 viridian .1 titanium-white .65", "#c4c391")
    red = paint("vermilion .6 titanium-white .3 alizarin .1", "#d0624a")
    madder = paint("alizarin .45 cobalt-violet .3 titanium-white .25", "#94445e")
    leaf = paint("cadmium-yellow .4 vermilion .2 titanium-white .4", "#e7b36a")
    R, L = p.rng, BOW - STERN
    p.touches(cream, 30, lambda x, y: math.hypot(x - SUN[0], y - SUN[1]) < 60, 5, 0.5, 0.05, (8, 16))   # the glow round it
    for dy in range(-7, 8, 2):                                             # the sun: a small disc of flat touches
        w = math.sqrt(max(0, 8.5 ** 2 - dy ** 2))
        p.line(sun, 2.5, [(SUN[0] - w, SUN[1] + dy), (SUN[0] + w, SUN[1] + dy)], 0.75)
    for i in range(34):                                                    # its broken track, widening toward us
        y = R.uniform(FAR + 6, 400)
        k = (y - FAR) / (400 - FAR)
        x = SUN[0] + R.gauss(0, 6 + 22 * k)
        w = 6 + 26 * k * R.uniform(0.5, 1)
        p.line(R.choice([sun, track, track]), 2 + 3 * k, [(x - w / 2, y), (x + w / 2, y + R.uniform(-1, 1))], 0.6)
    bow = (BOW, GUN + 2 - 8 - 1)
    base = (trunk_x(372) - 10, 372)
    p.line(rope, 1.5, [bow, (bow[0] + 40, bow[1] + 34), (base[0] - 30, base[1] - 10), base], 0.85)   # the mooring rope
    for y in range(120, 380, 14):                                          # the trunk broken into warm and cool
        x = trunk_x(y)
        p.line(R.choice([violet, blue, deep]), R.choice([4, 6]), [(x + R.uniform(-4, 6), y), (x + R.uniform(-4, 6), y + 16)], 0.6)
        if R.random() < 0.7:
            p.line(rose, 3, [(x - 9, y), (x - 8, y + 12)], 0.55)            # the side toward the sun
    p.touches(gold, 25, lambda x, y: in_bank(x, y) and abs(x - trunk_x(380)) < 30 and y < 410, 5, 0.7, -1.4, (8, 14))
    p.touches(violet, 15, lambda x, y: in_bank(x, y) and abs(x - trunk_x(380)) < 30 and y < 410, 5, 0.6, -1.4, (8, 14))
    for i in range(22):                                                    # the shore edge, found in short touches
        x = R.uniform(400, 615)
        y = bank_top(x) + R.uniform(-2, 4)
        p.line(R.choice([violet, blue, deep]), R.choice([3, 4, 5]), [(x - 7, y + 3.8), (x + 7, y - 3.8)], 0.55)
    for i in range(30):                                                    # fronds over the stiff right limb
        x = R.uniform(trunk_x(200), 595)
        y = 200 - (x - trunk_x(200)) * 0.75 + R.uniform(-12, 8)
        p.line(R.choice([gold, sage, gold]), 4, [(x, y - 20), (x - 1, y + R.uniform(12, 30))], 0.6)
    keel = lambda x: GUN + 2 - 8 * ((x - STERN) / L) ** 2 + max(1.5, 17 * (1 - (((x - STERN) / L - 0.42) / 0.62) ** 2))
    for i in range(18):                                                    # a broken dark waterline
        x = R.uniform(STERN + 12, BOW - 25)
        p.line(R.choice([deep, madder]), 3, [(x - R.uniform(4, 9), keel(x) + 1), (x + R.uniform(4, 9), keel(x) + 1.5)], 0.6)
    for i in range(14):                                                    # touches crossing the hull's edges
        x = R.uniform(STERN + 5, BOW - 15)
        p.line(R.choice([red, red, rose, sun]), 3, [(x - 3, keel(x) + R.uniform(1, 5)), (x + 3, keel(x) + R.uniform(1, 5))], 0.5)
    for i in range(16):                                                    # gold leaves on the water
        x, y = R.uniform(200, 470), R.uniform(325, 440)
        if not in_bank(x, y):
            p.add("dab", leaf, 3, 0.8, at=[round(x, 1), round(y, 1)], angle=R.uniform(-20, 20))


def p_sun():
    p = Pass("the sun reads as the sun",
             "a small round orange disc, no lighter than the mist, wrapped in a soft warm glow, so it "
             "reads at once as the sun through fog and not as a stray mark", "tight")
    glow = paint("titanium-white .75 vermilion .12 cadmium-yellow .13", "#f1cdb0")
    pink = paint("titanium-white .8 vermilion .1 cadmium-yellow .1", "#ecd0c3")
    sun = paint("titanium-white .5 vermilion .27 cadmium-yellow .23", "#ebab82")
    for r, c, o in [(48, pink, 0.8), (32, glow, 0.8), (20, glow, 0.9)]:  # the glow, wider and fainter outward
        p.line(c, r, [(SUN[0] - r * 0.6, SUN[1]), (SUN[0] + r * 0.6, SUN[1])], o, "glaze")
        p.line(c, r * 0.8, [(SUN[0], SUN[1] - r * 0.6), (SUN[0], SUN[1] + r * 0.6)], o, "glaze")
    for dy in range(-8, 9, 2):                                            # the disc, whole
        w = math.sqrt(max(0, 9 ** 2 - dy ** 2))
        p.line(sun, 2.5, [(SUN[0] - w, SUN[1] + dy), (SUN[0] + w, SUN[1] + dy)], 0.85)


PASSES = [p_envelope, p_seams, p_masses, p_structure, p_fronds, p_air_in_willow, p_willow_held, p_boat, p_mirror,
          p_boat_in_water, p_reflection_veiled, p_last_light, p_sun]


if __name__ == "__main__":
    args = sys.argv[1:]
    upto = int(args[args.index("--upto") + 1]) if "--upto" in args else len(PASSES)
    out = next((a for a in args if a.endswith(".json")), str(Path(__file__).parent / "rowing-boat.pal.json"))
    for f in PASSES[:upto]:
        f()
    doc = {"pal": "1.3", "title": "Red rowing boat under a willow, misty autumn morning (in Monet's manner)",
           "canvas": {"width": W, "height": H, "ground": "#efe6d6"},
           "paints": paints, "brushes": brushes, "passes": passes}
    Path(out).write_text(json.dumps(doc, indent=1))
    print(f"{len(passes)} passes, {sum(len(p['strokes']) for p in passes)} strokes: {out}")

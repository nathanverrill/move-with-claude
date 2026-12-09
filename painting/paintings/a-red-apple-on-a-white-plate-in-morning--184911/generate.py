"""'A red apple on a white plate in morning light', in Monet's manner, written as PAL.

    python3 generate.py [out.pal.json] [--upto N]

One function per intention (one pass each), big to small, at most four. --upto N writes only the
first N passes, so the painting can be looked at one intention at a time. Each pass has its own
seeded random, so changing a later pass never changes the ones before it. Palette: Monet's late
list (lead white as titanium white, cadmium yellow, vermilion, madder as alizarin, cobalt blue,
ultramarine, viridian, cobalt violet), two or three pigments a paint, no black and no earths.
Low sun from the upper left: whites gold in the light, blue and lilac in shade.
"""
import json
import math
import random
import sys
from pathlib import Path

W, H = 500, 400
paints, brushes, passes = {}, {}, []


def paint(recipe, color):
    """recipe 'cobalt-blue .2 titanium-white .8' -> its paint ID, registered once."""
    words = recipe.split()
    parts = [{"pigment": p, "parts": float(v)} for p, v in zip(words[::2], words[1::2])]
    pid = "+".join(f"{p['pigment']}:{p['parts']:g}" for p in parts)
    paints.setdefault(pid, {"color": color, "recipe": parts})
    return pid


def brush(shape, size, bristle=None):
    bid = f"{shape}-{size:g}" + (f"-{bristle}" if bristle else "")
    brushes.setdefault(bid, {"shape": shape, "size": size, **({"bristle": bristle} if bristle else {})})
    return bid


class Pass:
    def __init__(self, name, check, freedom):
        self.id = f"p{len(passes) + 1}"
        self.rng = random.Random(f"apple {self.id}")
        self.doc = {"id": self.id, "name": name, "check": check, "freedom": freedom, "strokes": []}
        passes.append(self.doc)

    def add(self, kind, p, b, opacity, technique="normal", pressure="medium", start="touch", end="lift", **geo):
        s = {"id": f"{self.id}.{len(self.doc['strokes']) + 1}", "type": kind, "paint": p, "brush": b,
             "opacity": round(opacity, 2)}
        if technique != "normal":
            s["technique"] = technique
        if pressure != "medium":
            s["pressure"] = pressure
        if start != "touch":
            s["start"] = start
        if end != "lift":
            s["end"] = end
        s.update(geo)
        self.doc["strokes"].append(s)

    def fill(self, p, x, y, w, h, opacity=0.9, technique="normal", size=60):
        self.add("fill", p, brush("flat", size, "stiff"), opacity, technique,
                 area={"x": x, "y": y, "width": w, "height": h})

    def line(self, p, b, pts, opacity=0.85, **handling):
        self.add("stroke", p, b, opacity, path=[[round(x, 1), round(y, 1)] for x, y in pts], **handling)

    def dab(self, p, b, x, y, angle, opacity=0.85, **handling):
        self.add("dab", p, b, opacity, at=[round(x, 1), round(y, 1)], angle=round(angle % 360, 1), **handling)

    def touches(self, p, b, n, area, opacity=0.75, angle=lambda x, y: 0.0, length=(8, 16), weight=None,
                bend=0.0, **handling):
        """n short touches of one paint inside area(x, y), each along angle(x, y) (radians) give or take."""
        R, k, tries = self.rng, 0, 0
        while k < n and tries < n * 80:
            tries += 1
            x, y = R.uniform(-6, W + 6), R.uniform(-6, H + 6)
            if not area(x, y) or (weight and R.random() > weight(x, y)):
                continue
            a = angle(x, y) + R.uniform(-0.3, 0.3)
            L = R.uniform(*length) / 2
            c = R.uniform(-1, 1) + bend * L * 0.3
            self.line(p, b, [(x - math.cos(a) * L, y - math.sin(a) * L),
                             (x - math.sin(a) * c, y + math.cos(a) * c),
                             (x + math.cos(a) * L, y + math.sin(a) * L)],
                      max(0.1, min(1, opacity + R.uniform(-0.12, 0.08))), **handling)
            k += 1


# ---- the scene ------------------------------------------------------------------------------
TABLE = 112                             # where the table's back edge meets the wall
PX, PY, PRX, PRY = 250, 262, 168, 84    # the plate's oval (seen from above at about 35 degrees)
WX, WY, WRX, WRY = 252, 266, 108, 52    # its well
AX, AY, AR = 222, 222, 54               # the apple, a little left of centre, sitting in the well
SHX, SHY = 20, 15                       # how far the low sun throws shadows, down and to the right
LIGHT = (-0.55, -0.62, 0.56)            # the sun, upper left and low


def in_ell(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1


def in_plate(x, y):
    return in_ell(x, y, PX, PY, PRX, PRY)


def in_well(x, y):
    return in_ell(x, y, WX, WY, WRX, WRY)


def in_apple(x, y):
    return math.hypot(x - AX, y - AY) < AR


def in_cloth(x, y):
    return y > TABLE and not in_plate(x, y)


def in_plate_shadow(x, y):              # the plate's shadow on the cloth: a crescent to the lower right
    return in_ell(x, y, PX + SHX, PY + SHY, PRX, PRY) and not in_plate(x, y)


def in_apple_shadow(x, y):              # the apple's shadow on the plate, long, to the lower right
    u, v = x - (AX + 58), y - (AY + 48)
    a = math.radians(14)
    return in_ell(u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a), 0, 0, 66, 25) \
        and in_plate(x, y) and not in_apple(x, y)


def apple_lit(x, y):                    # 0 in the turning shadow, 1 where the apple faces the sun
    nx, ny = (x - AX) / AR, (y - AY) / AR
    nz = math.sqrt(max(0.0, 1 - nx * nx - ny * ny))
    return max(0.0, nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2])


def round_apple(x, y):                  # touches turn round the sphere, across its radius
    return math.atan2(y - AY, x - AX) + math.pi / 2


def along_plate(x, y):                  # touches follow the plate's ellipses
    return math.atan2((y - PY) * PRX * PRX, (x - PX) * PRY * PRY) + math.pi / 2


def morning_glow(x, y):                 # the window light, strongest upper left
    return max(0.1, 1 - math.hypot(x + 40, y + 20) / 560)


# ---- the palette ----------------------------------------------------------------------------
CREAM = paint("titanium-white .86 cadmium-yellow .1 vermilion .04", "#f6ead0")
GOLD = paint("titanium-white .7 cadmium-yellow .25 vermilion .05", "#f0d79a")
WALL = paint("titanium-white .82 cadmium-yellow .12 vermilion .06", "#f1e2c2")
SKYBLUE = paint("titanium-white .78 cobalt-blue .16 cobalt-violet .06", "#c8d0e2")
BLUE = paint("titanium-white .7 cobalt-blue .22 cobalt-violet .08", "#b9c4e0")
LILAC = paint("titanium-white .72 cobalt-violet .2 vermilion .08", "#d8c3d6")
SHADE = paint("titanium-white .6 ultramarine .22 cobalt-violet .18", "#a69fcc")
DEEP = paint("titanium-white .35 ultramarine .35 cobalt-violet .3", "#8a7fb6")
PLATE = paint("titanium-white .9 cadmium-yellow .07 vermilion .03", "#faf1dc")
RED = paint("vermilion .8 cadmium-yellow .1 titanium-white .1", "#e0432a")
ORANGE = paint("vermilion .55 cadmium-yellow .3 titanium-white .15", "#f07a3c")
MADDER = paint("alizarin-crimson .6 vermilion .25 ultramarine .15", "#9a1f33")
PLUM = paint("alizarin-crimson .45 ultramarine .35 cobalt-violet .2", "#5e2550")
GREENGOLD = paint("cadmium-yellow .55 viridian .2 titanium-white .25", "#c6c862")
ROSE = paint("titanium-white .65 vermilion .2 alizarin-crimson .15", "#eab0ae")


# ---- the intentions ---------------------------------------------------------------------------
def p_envelope():
    p = Pass("the morning light over wall and cloth",
             "the whole canvas covered in a narrow, high field: a pale wall over a white cloth, both gold "
             "toward the upper left where the sun comes in and cooling to blue toward the lower right",
             "loose")
    p.fill(WALL, -15, -15, W + 30, TABLE + 25, 0.95)            # fills run off the edges: loose moves them
    p.fill(CREAM, -15, TABLE, W + 30, H - TABLE + 20, 0.95)
    p.fill(SKYBLUE, 260, -15, W - 245, TABLE + 20, 0.35, "glaze")    # the wall cools away from the window
    p.fill(BLUE, 300, 300, W - 285, H - 285, 0.3, "glaze")           # and the cloth toward the lower right
    big = brush("filbert", 10, "stiff")
    for y in (24, 62, 96):                                     # the sunlit patch on the wall, a soft glow
        p.line(GOLD, brush("mop", 40), [(-20, y), (110, y - 8), (250, y + 4)], 0.35, technique="glaze",
               pressure="light")
    p.fill(SKYBLUE, -15, TABLE - 18, W + 30, 20, 0.3, "glaze", 20)  # the wall's foot, in the table's shade
    p.line(SHADE, brush("flat", 6, "stiff"), [(-10, TABLE + 1), (180, TABLE - 1), (360, TABLE + 1.5),
                                               (510, TABLE - 1)], 0.6, end="taper")  # the table's back edge
    wall = lambda x, y: y < TABLE - 4
    upright = lambda x, y: math.pi / 2 + 0.15
    p.touches(GOLD, big, 55, wall, 0.3, upright, (14, 30), morning_glow, pressure="light", technique="dry")
    p.touches(SKYBLUE, big, 45, wall, 0.28, upright, (14, 30), lambda x, y: 1.1 - morning_glow(x, y),
              pressure="light", technique="dry")
    p.touches(LILAC, big, 18, wall, 0.22, upright, (14, 30), pressure="light", technique="dry")
    rake = lambda x, y: 0.32                                   # cloth touches lie along the raking light
    p.touches(GOLD, big, 90, in_cloth, 0.38, rake, (16, 34), lambda x, y: morning_glow(x, y) ** 2, end="taper")
    p.touches(CREAM, big, 90, in_cloth, 0.5, rake, (16, 34), end="taper")
    p.touches(BLUE, big, 90, in_cloth, 0.32, rake, (16, 34), lambda x, y: (1.1 - morning_glow(x, y)) ** 2,
              end="taper", pressure="light")
    p.touches(LILAC, big, 25, in_cloth, 0.25, rake, (16, 34), pressure="light", technique="dry")


def p_masses():
    p = Pass("the plate, the apple and their shadows as masses",
             "the plate's pale oval and its well, the red round of the apple sitting in it, and the "
             "blue-violet shadows they throw down to the right: placement, proportion and value only",
             "some")
    flat = brush("flat", 22, "stiff")
    for y in range(PY - PRY + 6, PY + PRY - 4, 11):           # plate shadow on the cloth, first, beneath
        yy = y + SHY
        half = PRX * math.sqrt(max(0, 1 - ((yy - PY - SHY) / PRY) ** 2))
        p.line(SHADE, flat, [(PX + SHX + half * 0.1, yy), (PX + SHX + half * 0.55, yy + 1),
                             (PX + SHX + half - 4, yy - 1)], 0.6, end="taper")
    for y in range(PY - PRY + 7, PY + PRY - 3, 10):           # the plate laid in, flat across, to its edge
        half = PRX * math.sqrt(max(0, 1 - ((y - PY) / PRY) ** 2)) - 5
        p.line(PLATE, flat, [(PX - half, y), (PX, y + 0.8), (PX + half, y)], 0.85, start="press")
    mid = brush("filbert", 12)
    for t in range(0, 360, 18):                                # the well, in cool blue, round its ellipse
        a, b = math.radians(t), math.radians(t + 26)
        p.line(SKYBLUE, mid, [(WX + WRX * 0.8 * math.cos(a), WY + WRY * 0.8 * math.sin(a)),
                              (WX + WRX * 0.8 * math.cos(b), WY + WRY * 0.8 * math.sin(b))], 0.5)
    for t in range(200, 330, 14):                              # the far inner wall, which faces away: lilac
        a, b = math.radians(t), math.radians(t + 18)
        p.line(LILAC, mid, [(WX + WRX * math.cos(a), WY + WRY * math.sin(a)),
                            (WX + WRX * math.cos(b), WY + WRY * math.sin(b))], 0.55)
    for t in range(15, 120, 14):                               # the plate's near right lip turns from the sun
        a, b = math.radians(t), math.radians(t + 18)
        p.line(BLUE, mid, [(PX + (PRX - 9) * math.cos(a), PY + (PRY - 7) * math.sin(a)),
                           (PX + (PRX - 9) * math.cos(b), PY + (PRY - 7) * math.sin(b))], 0.6)
    p.touches(SHADE, mid, 34, in_apple_shadow, 0.7, lambda x, y: math.radians(14), (14, 26))  # apple's shadow
    p.touches(DEEP, mid, 14, lambda x, y: in_apple_shadow(x, y) and math.hypot(x - AX - 22, y - AY - 40) < 30,
              0.6, lambda x, y: math.radians(14), (10, 18))
    body = brush("filbert", 18, "stiff")                       # the apple: strokes curling round the sphere
    for r in (44, 32, 20, 9):
        for t in range(0, 360, 24 if r > 20 else 45):
            a, b = math.radians(t), math.radians(t + (34 if r > 20 else 60))
            mx, my = AX + r * math.cos((a + b) / 2), AY + r * math.sin((a + b) / 2)
            lit = apple_lit(mx, my)
            col = ORANGE if lit > 0.82 else RED if lit > 0.45 else MADDER if lit > 0.15 else PLUM
            p.line(col, body, [(AX + r * math.cos(a), AY + r * math.sin(a)), (mx, my),
                               (AX + r * math.cos(b), AY + r * math.sin(b))], 0.9, start="press",
                   end="taper", pressure="heavy" if r > 20 else "medium")


def p_surfaces():
    p = Pass("every surface in broken colour, edges melted into air",
             "the apple turns as one smooth red sphere built of touches, sitting on the plate with a dark "
             "contact and one joined violet shadow; the plate reads white though made of gold, cream, blue "
             "and lilac, its rim whole all round; the cloth and wall calm, smaller touches toward the back",
             "some")
    soft = brush("filbert", 9, "soft")
    small = brush("filbert", 6, "soft")
    R = p.rng
    # the wall and the back edge: a calming veil, then the edge broken by both colours crossing it
    p.touches(WALL, brush("filbert", 14, "stiff"), 40, lambda x, y: y < TABLE - 6, 0.35,
              lambda x, y: 0.05, (30, 60), technique="dry", pressure="light")
    for x in range(-6, W + 10, 19):
        x += R.uniform(-5, 5)
        p.line(CREAM if R.random() < 0.5 else GOLD, small, [(x, TABLE + R.uniform(2, 7)), (x + R.uniform(8, 16),
               TABLE - R.uniform(1, 4))], 0.6, end="taper")
    # the cloth: a dry veil to calm it, then touches that shrink toward the back
    p.touches(CREAM, brush("filbert", 16, "stiff"), 45, in_cloth, 0.4, lambda x, y: 0.3, (30, 60),
              technique="dry", pressure="light")
    depth = lambda x, y: (y - TABLE) / (H - TABLE)
    for col, n, w in ((GOLD, 50, lambda x, y: morning_glow(x, y) ** 2), (CREAM, 70, None),
                      (BLUE, 45, lambda x, y: (1.1 - morning_glow(x, y)) ** 2)):
        p.touches(col, small, n, lambda x, y: in_cloth(x, y) and depth(x, y) < 0.35 and not in_plate_shadow(x, y),
                  0.5, lambda x, y: 0.15, (6, 12), w, end="taper")
    p.touches(CREAM, soft, 26, lambda x, y: x > 330 and y > 330 and not in_plate_shadow(x, y), 0.55,
              lambda x, y: 0.3, (14, 26), end="taper")              # break the blue corner with cloth light
    p.touches(LILAC, soft, 30, in_plate_shadow, 0.5, along_plate, (12, 24), pressure="light")  # cool the crescent
    p.touches(BLUE, soft, 20, in_plate_shadow, 0.45, along_plate, (12, 24), pressure="light")
    # the plate: pale colours along its ellipses, gold where it faces the sun, blue where it turns away
    ring = lambda x, y: in_plate(x, y) and not in_well(x, y) and not in_apple(x, y)
    left = lambda x, y: max(0.05, (PX + 40 - x) / (2 * PRX))
    right = lambda x, y: max(0.05, (x - PX + 40) / (2 * PRX))
    p.touches(PLATE, soft, 70, ring, 0.75, along_plate, (14, 28), bend=1)
    p.touches(GOLD, soft, 40, ring, 0.55, along_plate, (12, 24), left, bend=1)
    p.touches(BLUE, soft, 32, ring, 0.5, along_plate, (12, 24), right, bend=1)
    for t in range(100, 260, 11):                               # the rim at the left, in sunlight: gold lip
        a, b = math.radians(t + R.uniform(-3, 3)), math.radians(t + 13)
        p.line(GOLD if t > 140 else CREAM, small, [(PX + (PRX - 3) * math.cos(a), PY + (PRY - 2) * math.sin(a)),
                                                   (PX + (PRX - 3) * math.cos(b), PY + (PRY - 2) * math.sin(b))],
               0.7, end="taper")
    for t in range(95, 175, 16):                                # and a broken lilac edge under it
        a, b = math.radians(t + R.uniform(-4, 4)), math.radians(t + 12)
        p.line(LILAC, small, [(PX + (PRX + 2) * math.cos(a), PY + (PRY + 3) * math.sin(a)),
                              (PX + (PRX + 2) * math.cos(b), PY + (PRY + 3) * math.sin(b))], 0.45, pressure="light")
    well = lambda x, y: in_well(x, y) and not in_apple(x, y) and not in_apple_shadow(x, y)
    p.touches(SKYBLUE, soft, 40, well, 0.55, along_plate, (12, 24), lambda x, y: 1 - left(x, y), bend=1)
    p.touches(CREAM, soft, 36, well, 0.6, along_plate, (12, 24), bend=1)
    p.touches(GOLD, soft, 18, lambda x, y: well(x, y) and x > WX + 40, 0.55, along_plate, (10, 20))  # inner wall in sun
    p.touches(ROSE, small, 14, lambda x, y: well(x, y) and 0 < math.hypot(x - AX, y - AY) - AR < 18,
              0.5, round_apple, (8, 14))                       # the apple's red thrown into the white
    # the apple's shadow: one joined violet, from its foot to the lower right, warm near the apple
    for k in range(9):
        y0 = AY + 30 + k * 4.5 + R.uniform(-1, 1)
        x0 = AX + 18 - k * 1.5
        L = 95 - abs(k - 4) * 14
        p.line(SHADE if k % 3 else DEEP, brush("filbert", 11, "soft"),
               [(x0, y0), (x0 + L * 0.5, y0 + L * 0.13 + R.uniform(-2, 2)), (x0 + L, y0 + L * 0.25)],
               0.55, end="taper")
    p.touches(ROSE, small, 8, lambda x, y: in_apple_shadow(x, y) and math.hypot(x - AX, y - AY) < AR + 22,
              0.45, lambda x, y: math.radians(14), (8, 14))
    # the apple: smooth soft touches turning round the sphere, light to dark, each overlapping the next
    for col, lo, hi, n in ((PLUM, 0, 0.22, 40), (MADDER, 0.12, 0.5, 70), (RED, 0.38, 0.85, 90),
                           (ORANGE, 0.72, 1.1, 45), (GREENGOLD, 0.6, 1.1, 8)):
        area = lambda x, y, lo=lo, hi=hi: math.hypot(x - AX, y - AY) < AR - 5 and lo <= apple_lit(x, y) < hi
        if col == GREENGOLD:
            area = lambda x, y: math.hypot(x - AX + 6, y - AY + 38) < 12     # round the stem's hollow
        p.touches(col, soft, n, area, 0.85, round_apple, (9, 18), bend=1.2, start="press", end="taper")
    for t in range(0, 360, 12):                                 # its silhouette, smooth, in the colour beneath
        a, b = math.radians(t + R.uniform(-3, 3)), math.radians(t + 15)
        mx, my = AX + (AR - 3) * math.cos((a + b) / 2), AY + (AR - 3) * math.sin((a + b) / 2)
        lit = apple_lit(mx, my)
        col = RED if lit > 0.5 else MADDER if lit > 0.12 else PLUM
        p.line(col, small, [(AX + (AR - 3) * math.cos(a), AY + (AR - 3) * math.sin(a)), (mx, my),
                            (AX + (AR - 3) * math.cos(b), AY + (AR - 3) * math.sin(b))], 0.9, end="taper")
    for t in range(15, 165, 9):                                 # the dark where it meets the plate
        a, b = math.radians(t), math.radians(t + 11)
        p.line(PLUM if 40 < t < 140 else MADDER, small,
               [(AX + AR * 0.92 * math.cos(a), AY + AR * 0.97 * math.sin(a) + 3),
                (AX + AR * 0.92 * math.cos(b), AY + AR * 0.97 * math.sin(b) + 3)], 0.7, pressure="light")
    p.touches(SKYBLUE, small, 10, lambda x, y: 0 < math.hypot(x - AX, y - AY) - AR < 5 and apple_lit(x, y) > 0.5,
              0.35, round_apple, (6, 10), pressure="light")    # a breath of air across the lit edge


def p_last_light():
    p = Pass("last light, and the space behind the plate",
             "the apple reads as an apple, deep red with one cream glint on its sunlit shoulder, a stem in "
             "its hollow and a dark where it rests; the plate's rim whole and light; the wall a soft, "
             "quiet plane behind a readable table edge, so the table recedes",
             "some")
    R = p.rng
    soft = brush("filbert", 9, "soft")
    small = brush("filbert", 6, "soft")
    # the wall steps back: a thin, soft veil in long level touches, cooler away from the window
    veil = brush("mop", 24)
    for y in range(4, TABLE - 8, 13):
        x = R.uniform(-30, 0)
        while x < W:
            L = R.uniform(70, 140)
            col = WALL if morning_glow(x, y) > 0.55 else SKYBLUE
            p.line(col, veil, [(x, y + R.uniform(-2, 2)), (x + L / 2, y + R.uniform(-3, 3)), (x + L, y + R.uniform(-2, 2))],
                   R.uniform(0.3, 0.45), technique="glaze", pressure="light")
            x += L * R.uniform(0.75, 1.0)
    # the table edge: the wall's foot in lilac shade above, the sunlit lip of the cloth below
    x = -8
    while x < W + 8:
        L = R.uniform(30, 60)
        p.line(LILAC, small, [(x, TABLE - 4 + R.uniform(-1, 1)), (x + L, TABLE - 3 + R.uniform(-1, 1))],
               0.55, end="taper")
        p.line(CREAM if x > 260 else GOLD, small, [(x + 5, TABLE + 4 + R.uniform(-1, 1)),
                                                   (x + L + 5, TABLE + 3 + R.uniform(-1, 1))], 0.7, end="taper")
        x += L * 0.85
    p.touches(CREAM, soft, 30, lambda x, y: x < 10 and y > 20, 0.7, lambda x, y: 0.3, (10, 18))  # tidy the left edge
    # the cloth at the left: a soft veil of light so it leads to the plate instead of fizzing
    p.touches(CREAM, brush("filbert", 14, "soft"), 30, lambda x, y: in_cloth(x, y) and x < PX - 90, 0.4,
              lambda x, y: 0.3, (24, 44), technique="glaze", pressure="light")
    # the plate's rim: lighten the heavy crescent at the lower right, close the ellipse at the left
    p.touches(LILAC, soft, 24, lambda x, y: in_plate_shadow(x, y) or (in_plate(x, y) and not
              in_ell(x, y, PX, PY, PRX - 12, PRY - 10) and x > PX + 40 and y > PY), 0.5, along_plate, (12, 22),
              pressure="light")
    for t in range(80, 200, 9):
        a, b = math.radians(t + R.uniform(-2, 2)), math.radians(t + 11)
        p.line(SHADE, brush("round", 3, "soft"), [(PX + (PRX + 1) * math.cos(a), PY + (PRY + 1) * math.sin(a)),
                                                   (PX + (PRX + 1) * math.cos(b), PY + (PRY + 1) * math.sin(b))],
               0.45, pressure="light", end="taper")
    p.touches(PLATE, small, 12, lambda x, y: in_well(x, y) and 0 < math.hypot(x - AX, y - AY) - AR < 26 and x > AX
              and y < AY + 10, 0.8, round_apple, (8, 14))      # cover the stray rose marks behind the apple
    # the apple: red, not orange; madder carried higher; the orange kept to a few touches in the light
    for col, lo, hi, n in ((MADDER, 0.25, 0.6, 40), (RED, 0.5, 0.95, 50), (ORANGE, 0.85, 1.1, 8)):
        p.touches(col, soft, n, lambda x, y, lo=lo, hi=hi: math.hypot(x - AX, y - AY) < AR - 8
                  and lo <= apple_lit(x, y) < hi, 0.75, round_apple, (8, 16), bend=1.2, start="press", end="taper")
    SX, SY = AX - 6, AY - 38                                    # the stem's hollow, seen from above
    p.touches(MADDER, small, 8, lambda x, y: math.hypot(x - SX, y - SY) < 11, 0.8, round_apple, (6, 10))
    p.touches(GREENGOLD, small, 5, lambda x, y: 8 < math.hypot(x - SX, y - SY) < 16 and y < SY, 0.45,
              round_apple, (5, 9), pressure="light")
    p.line(PLUM, brush("rigger", 2), [(SX, SY + 2), (SX + 3, SY - 6), (SX + 9, SY - 13)], 0.95,
           start="press", end="taper")
    for t in range(30, 150, 8):                                # the dark where it rests, deeper and lower
        a, b = math.radians(t), math.radians(t + 10)
        p.line(PLUM, brush("round", 5, "soft"), [(AX + AR * 0.95 * math.cos(a), AY + AR * 0.98 * math.sin(a) + 1),
                                                 (AX + AR * 0.95 * math.cos(b), AY + AR * 0.98 * math.sin(b) + 1)],
               0.8, start="press")
    p.touches(DEEP, small, 8, lambda x, y: in_apple_shadow(x, y) and math.hypot(x - AX - 12, y - AY - AR) < 16, 0.7,
              lambda x, y: math.radians(14), (8, 14))
    # last light: one loaded cream glint on the sunlit shoulder, a cooler reflected light on the turning side
    p.dab(PLATE, brush("filbert", 7, "stiff"), AX - 22, AY - 20, -40, 0.95, pressure="heavy", start="press")
    p.dab(CREAM, brush("round", 4, "soft"), AX - 15, AY - 26, -30, 0.9)
    p.line(SHADE, small, [(AX + 30, AY + 38), (AX + 41, AY + 27), (AX + 47, AY + 14)], 0.45, pressure="light",
           end="taper")
    for x, y in ((PX - 150, PY - 18), (PX - 120, PY - 50), (PX + 60, PY - 70)):  # glints on the sunward lip
        p.dab(PLATE, brush("round", 4, "stiff"), x + R.uniform(-3, 3), y + R.uniform(-2, 2), R.uniform(-20, 10), 0.9)


def build(upto):
    for f in (p_envelope, p_masses, p_surfaces, p_last_light)[:upto]:
        f()
    return {"title": "A red apple on a white plate, morning light (after Monet)",
            "canvas": {"width": W, "height": H, "ground": "#f4ecdc"},
            "paints": paints, "brushes": brushes, "passes": passes}


if __name__ == "__main__":
    args = sys.argv[1:]
    upto = 99
    if "--upto" in args:
        i = args.index("--upto")
        upto = int(args[i + 1])
        del args[i:i + 2]
    out = Path(args[0]) if args else Path(__file__).with_name(Path(__file__).parent.name + ".pal.json")
    out.write_text(json.dumps(build(upto), indent=1) + "\n")
    n = sum(len(p["strokes"]) for p in passes)
    print(f"{out}: {len(passes)} passes, {n} strokes")

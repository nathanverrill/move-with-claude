"""Plans for 'Squirrel in an autumn tree, morning', in Monet's manner.
Low October sun from the upper left through haze; shadows violet and blue, never black.
Writes pass files into plans/ next to this script. p5, the squirrel as painted, was written by hand."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "app"))  # painter, when run on its own
from painter.generate import Generator  # noqa: E402

W, H = 600, 450
g = Generator(seed=1872, width=W, height=H, out=Path(__file__).parent / "plans")
touches, write = g.touches, g.write


# the tree: trunk centre line and half-width by height
def trunk_x(y):
    return 395 + (450 - y) * 0.06 + 6 * math.sin(y / 70)


def trunk_hw(y):
    return 16 + y / 450 * 14


def in_trunk(x, y):
    return abs(x - trunk_x(y)) < trunk_hw(y)


# branch: a thick curve from the trunk out to the left, where the squirrel sits
BRANCH = [(trunk_x(270), 268), (330, 252), (260, 246), (190, 236), (120, 238)]


def near_branch(x, y, w=9):
    for (x1, y1), (x2, y2) in zip(BRANCH, BRANCH[1:]):
        t = max(0, min(1, ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / ((x2 - x1) ** 2 + (y2 - y1) ** 2)))
        px, py = x1 + t * (x2 - x1), y1 + t * (y2 - y1)
        taper = w * (1 - 0.5 * (x2 < x1 and (330 - px) / 210))
        if math.hypot(x - px, y - py) < taper:
            return True
    return False


# canopy masses (centre x, y, radius x, radius y): golden foliage
CANOPY = [(470, 80, 130, 85), (300, 70, 140, 70), (560, 230, 70, 90), (115, 140, 90, 55), (470, 330, 60, 40)]


def in_canopy(x, y):
    return any(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1 for cx, cy, rx, ry in CANOPY)


def lit(x, y):  # the light comes from the upper left
    return max(0.15, 1 - (x / W) * 0.6 - (y / H) * 0.5)


# squirrel: sits upright on the branch at about x 250, facing left
SQ = {"body": (256, 218, 15, 22), "head": (240, 192, 11, 10), "tail": (282, 205, 16, 34)}


def in_ellipse(x, y, e):
    cx, cy, rx, ry = e
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1


# 1. the air: sky, morning haze, distant woods and a sunlit meadow, seams melted by glazes
p = ["brush cerulean/titanium-white:0.65 70 0.9 flat", "wash 0 0 600 240",
     "brush rose/naples-yellow:0.4 70 0.35 glaze", "wash 0 40 600 220",
     "brush cobalt-blue/violet:0.35 60 0.45 flat", "wash 0 180 600 160",
     "brush sap-green/naples-yellow:0.45 70 0.7 flat", "wash 0 315 600 135",
     "brush cerulean/violet:0.4 60 0.3 glaze", "wash 0 160 600 70",
     "brush violet/naples-yellow:0.5 50 0.3 glaze", "wash 0 290 600 60"]
p += touches(["cerulean/titanium-white:0.55", "naples-yellow/titanium-white:0.3", "rose/titanium-white:0.5"],
             140, lambda x, y: y < 220, 5, 0.5, "round", angle=0.15, length=(10, 20))
p += touches(["violet/cerulean:0.5", "cobalt-blue/titanium-white:0.45", "viridian/violet:0.5", "rose/violet:0.5"],
             140, lambda x, y: 180 < y < 330, 5, 0.5, "round", angle=1.45, length=(8, 16))
p += touches(["sap-green/cadmium-yellow:0.45", "yellow-ochre/naples-yellow:0.4", "viridian/cerulean:0.4"],
             130, lambda x, y: y > 320, 5, 0.6, "round", angle=0.1, length=(10, 22))
p += touches(["violet/cobalt-blue:0.4", "ultramarine/violet:0.5"],  # the tree's shadow falls down and right
             60, lambda x, y: y > 400 and 400 < x < 600, 5, 0.55, "round", angle=0.2, length=(10, 22))
write("p1", "morning air and distant woods", p)

# 2. the tree: lit side warm, shadow side violet-blue; no brown-black anywhere
p = ["brush violet/burnt-umber:0.4 34 0.9 round"]
pts = " ".join(f"{trunk_x(y):.1f} {y}" for y in range(460, -20, -40))
p.append(f"stroke {pts}")
p.append("brush prussian-blue/violet:0.5 16 0.75 round")
p.append("stroke " + " ".join(f"{trunk_x(y) + trunk_hw(y) * 0.55:.1f} {y}" for y in range(460, -20, -40)))
p.append("brush yellow-ochre/cadmium-orange:0.3 10 0.85 dry")
p.append("stroke " + " ".join(f"{trunk_x(y) - trunk_hw(y) * 0.55:.1f} {y}" for y in range(460, -20, -40)))
p.append("brush naples-yellow/rose:0.3 5 0.8 dry")
p.append("stroke " + " ".join(f"{trunk_x(y) - trunk_hw(y) * 0.7:.1f} {y}" for y in range(450, 0, -50)))
p.append("brush violet/burnt-sienna:0.4 16 0.9 round")
p.append("stroke " + " ".join(f"{x:.1f} {y:.1f}" for x, y in BRANCH))
p.append("brush yellow-ochre/naples-yellow:0.4 5 0.85 dry")
p.append("stroke " + " ".join(f"{x:.1f} {y - 5:.1f}" for x, y in BRANCH))
p.append("brush prussian-blue/violet:0.6 4 0.6 round")
p.append("stroke " + " ".join(f"{x:.1f} {y + 5:.1f}" for x, y in BRANCH))
# upper limbs into the canopy
for limb in [[(trunk_x(150), 150), (450, 100), (500, 50), (520, 0)],
             [(trunk_x(120), 120), (340, 95), (270, 70), (200, 60)],
             [(trunk_x(200), 200), (470, 205), (540, 190), (600, 170)]]:
    p.append("brush violet/burnt-umber:0.5 7 0.85 round")
    p.append("stroke " + " ".join(f"{x:.1f} {y:.1f}" for x, y in limb))
write("p2", "trunk and limbs", p)

# 3. foliage, shadowed masses first: blue-green and violet under the gold
woods = lambda x, y: 140 + 18 * math.sin(x / 37) + 10 * math.sin(x / 13) < y < 300  # a ragged treeline
p = ["brush viridian/violet:0.45 50 0.4 glaze", "wash 0 150 600 130",
     "brush sap-green/cerulean:0.5 40 0.3 glaze", "wash 0 130 600 50"]
p += touches(["viridian/violet:0.35", "sap-green/violet:0.45", "viridian/cerulean:0.5", "rose/violet:0.4"],
             150, woods, 5, 0.55, "round", angle=1.5, length=(8, 16))
p += touches(["viridian/violet:0.4", "sap-green/cobalt-blue:0.4", "violet/alizarin:0.3"],
            260, lambda x, y: in_canopy(x, y) and not in_trunk(x, y), 5, 0.75, "round", length=(7, 14),
            weight=lambda x, y: 1 - lit(x, y) * 0.6)
write("p3", "foliage in shadow", p)

# 4. foliage in sun: separate touches of clean gold, orange and green that merge at a distance
p = touches(["cadmium-yellow/titanium-white:0.2", "cadmium-orange/cadmium-yellow:0.3", "yellow-ochre",
             "cadmium-orange/cadmium-red:0.25", "sap-green/cadmium-yellow:0.4"],
            190, lambda x, y: in_canopy(x, y), 5, 0.85, "round", length=(6, 12), weight=lit)
p += touches(["cadmium-yellow/rose:0.15", "cadmium-orange/alizarin:0.3"],
             70, lambda x, y: y > 380 and not in_trunk(x, y), 4, 0.75, "round", length=(5, 10))  # leaves on the ground
write("p4", "foliage in sun", p)

# 5. the squirrel: warm orange where the light lands, violet in its shadow
p = ["brush burnt-sienna/cadmium-orange:0.4 9 0.9 round"]
# the tail: a plume curving up behind the body
p.append("stroke 270 238 292 222 300 196 292 172 276 168")
p.append("brush cadmium-orange/burnt-sienna:0.4 7 0.85 dry")
p.append("stroke 272 234 288 216 294 192 286 176 276 172")
p.append("brush burnt-sienna/cadmium-orange:0.3 13 0.95 round")
p.append("stroke 258 238 256 218 250 202")  # body
p.append("brush burnt-sienna/cadmium-orange:0.35 9 0.95 round")
p.append("stroke 248 196 238 190 230 192")  # head
p.append("brush burnt-sienna 3 0.95 round")
p.append("stroke 239 186 238 178")  # ear tufts
p.append("stroke 245 186 246 178")
p.append("brush naples-yellow/titanium-white:0.3 4 0.85 round")
p.append("stroke 251 228 249 214 246 204")  # pale chest, lit
p.append("brush cadmium-yellow/cadmium-orange:0.4 2.5 0.8 dry")
p.append("stroke 252 206 246 200 238 196")  # rim light along the head and back
p.append("stroke 284 180 296 196 292 220")
p.append("brush violet/burnt-sienna:0.35 4 0.7 round")
p.append("stroke 264 238 266 224 262 210")  # shadow side
p.append("stroke 276 236 268 238 258 240")  # shadow under it on the branch
p.append("brush prussian-blue/alizarin:0.4 1.8 1 round")
p.append("dab 235 190")  # eye
p.append("brush cadmium-orange/burnt-sienna:0.4 3 0.9 round")
p.append("stroke 248 222 242 214 238 210")  # forepaws, holding something
p.append("brush yellow-ochre/burnt-sienna:0.3 4 0.95 round")
p.append("dab 236 210")  # an acorn
write("p5-first-try", "the squirrel (first try, undone)", p)

# 6. last light: highlights and veils that tie it together
p = ["brush burnt-sienna/cadmium-orange:0.4 14 0.95 round",          # a fuller tail
     "stroke 270 236 282 216 288 194 284 176 276 166",
     "brush cadmium-orange/burnt-sienna:0.4 6 0.8 dry",
     "stroke 272 232 284 212 290 192 286 174"]
p += touches(["cadmium-yellow/titanium-white:0.2", "cadmium-orange/cadmium-yellow:0.3", "yellow-ochre",
              "cadmium-orange/cadmium-red:0.25", "sap-green/cadmium-yellow:0.4"],
             90, lambda x, y: in_canopy(x, y) and not in_ellipse(x, y, (262, 205, 50, 50)), 5, 0.8, "round",
             length=(6, 12), weight=lit)
p += touches(["titanium-white/naples-yellow:0.4", "cadmium-yellow/titanium-white:0.5"],
            40, lambda x, y: in_canopy(x, y) and x < 420 and not in_ellipse(x, y, (262, 205, 50, 50)), 4, 0.85, "round", length=(3, 7), weight=lit)
p += ["brush rose/naples-yellow:0.5 110 0.12 glaze",  # the morning haze over the left, soft at every edge
      "stroke -30 40 120 60 260 100", "stroke -30 170 90 160 200 190"]
p += touches(["cerulean/titanium-white:0.5"], 30,
             lambda x, y: in_canopy(x, y) and not in_trunk(x, y), 5, 0.7, "round", length=(3, 6))  # sky holes
write("p6", "last light", p)
print("ok")

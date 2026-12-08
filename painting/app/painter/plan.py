"""Stroke plans: the text Claude writes to paint one pass.

One instruction per line. Coordinates are millimetres from the canvas's top-left
corner; sizes are millimetres too.

    # sky                          the first '#' line names the pass; later ones are comments
    brush ultramarine 30 0.8 flat  COLOR SIZE [OPACITY 0-1] [round|flat|dry|glaze]
    wash 0 0 600 200               x y w h: an area laid in with overlapping horizontal strokes
    stroke 20 40 200 35 380 50     a stroke through two or more points (curved through three or more)
    dab 120 80 140 82 160 79       one short touch at each point

COLOR is a pigment name (`python3 -m painter palette`), #rgb or #rrggbb, or a
mix: `ultramarine/titanium-white` is half and half, `ultramarine/titanium-white:0.25`
is a quarter white.
"""

PALETTE = {
    "titanium-white": "#f4f1ea",
    "naples-yellow": "#f0d9a0",
    "cadmium-yellow": "#f2c230",
    "yellow-ochre": "#c89a3c",
    "cadmium-orange": "#e57b28",
    "cadmium-red": "#c8312b",
    "alizarin": "#8e1f2f",
    "rose": "#d77a8c",
    "violet": "#5b3f8c",
    "ultramarine": "#2a3f9d",
    "cobalt-blue": "#1f5fae",
    "cerulean": "#3d8fc6",
    "prussian-blue": "#1d3448",
    "viridian": "#2e7d6b",
    "sap-green": "#4f6b2a",
    "burnt-sienna": "#8a4a2b",
    "raw-umber": "#5d4a36",
    "burnt-umber": "#4a3326",
    "payne-grey": "#3e4a54",
    "ivory-black": "#1c1b1a",
}

BRUSHES = ("round", "flat", "dry", "glaze")
MARGIN = 50  # mm a stroke may run off the canvas edge, as a brush does


class PlanError(ValueError):
    def __init__(self, problems):
        self.problems = problems
        super().__init__("\n".join(problems))


def _hex(c):
    c = c.lower()
    if len(c) == 4 and c[0] == "#":
        c = "#" + "".join(ch * 2 for ch in c[1:])
    if len(c) == 7 and c[0] == "#" and all(ch in "0123456789abcdef" for ch in c[1:]):
        return c
    return None


def color(text):
    """A pigment name, a hex colour or a mix 'a/b[:t]', as #rrggbb. Raises ValueError."""
    if "/" in text:
        a, _, rest = text.partition("/")
        b, _, t = rest.partition(":")
        t = float(t) if t else 0.5
        if not 0 <= t <= 1:
            raise ValueError(f"mix amount {t} is not between 0 and 1")
        ca, cb = color(a), color(b)
        mixed = [round(int(ca[i:i + 2], 16) * (1 - t) + int(cb[i:i + 2], 16) * t) for i in (1, 3, 5)]
        return "#" + "".join(f"{v:02x}" for v in mixed)
    h = PALETTE.get(text.lower()) or _hex(text)
    if not h:
        raise ValueError(f"unknown colour {text!r}: use a pigment name (painter palette), #rrggbb or a/b mix")
    return h


def _numbers(words, lineno, problems):
    try:
        return [float(w) for w in words]
    except ValueError:
        problems.append(f"line {lineno}: expected numbers, got {' '.join(words)!r}")
        return None


def parse(text, width, height):
    """Returns (name, strokes). Each stroke is a dict the page renders. Raises PlanError."""
    name, problems, strokes = None, [], []
    brush = None

    def inside(pts, lineno):
        for x, y in pts:
            if not (-MARGIN <= x <= width + MARGIN and -MARGIN <= y <= height + MARGIN):
                problems.append(f"line {lineno}: point {x:g},{y:g} is off the {width:g}x{height:g} mm canvas")
                return False
        return True

    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            if name is None:
                name = line.lstrip("#").strip() or None
            continue
        op, *args = line.split()
        op = op.lower()
        if op == "brush":
            if len(args) < 2:
                problems.append(f"line {lineno}: brush COLOR SIZE [OPACITY] [{'|'.join(BRUSHES)}]")
                continue
            try:
                c = color(args[0])
            except ValueError as e:
                problems.append(f"line {lineno}: {e}")
                continue
            kind, opacity, size = "round", 0.9, None
            try:
                size = float(args[1])
                for a in args[2:]:
                    if a.lower() in BRUSHES:
                        kind = a.lower()
                    else:
                        opacity = float(a)
            except ValueError:
                problems.append(f"line {lineno}: brush size and opacity are numbers, kinds are {', '.join(BRUSHES)}")
                continue
            if not 0.2 <= size <= 300:
                problems.append(f"line {lineno}: brush size {size:g} mm is not between 0.2 and 300")
                continue
            if not 0 < opacity <= 1:
                problems.append(f"line {lineno}: opacity {opacity:g} is not between 0 and 1")
                continue
            brush = {"color": c, "size": size, "opacity": opacity, "brush": kind}
        elif op in ("stroke", "dab", "wash"):
            if brush is None:
                problems.append(f"line {lineno}: {op} before any brush line")
                continue
            nums = _numbers(args, lineno, problems)
            if nums is None:
                continue
            if op == "wash":
                if len(nums) != 4 or nums[2] <= 0 or nums[3] <= 0:
                    problems.append(f"line {lineno}: wash X Y W H, with W and H above 0")
                    continue
                x, y, w, h = nums
                if inside([(x, y), (x + w, y + h)], lineno):
                    strokes.append({"kind": "wash", "rect": [x, y, w, h], **brush})
                continue
            if len(nums) % 2 or (op == "stroke" and len(nums) < 4) or not nums:
                problems.append(f"line {lineno}: {op} takes x y pairs" + (", at least two" if op == "stroke" else ""))
                continue
            pts = [[nums[i], nums[i + 1]] for i in range(0, len(nums), 2)]
            if not inside(pts, lineno):
                continue
            if op == "stroke":
                strokes.append({"kind": "stroke", "pts": pts, **brush})
            else:
                strokes.extend({"kind": "dab", "pts": [p], **brush} for p in pts)
        else:
            problems.append(f"line {lineno}: unknown instruction {op!r} (brush, stroke, dab, wash, # name)")
    if not strokes and not problems:
        problems.append("the plan paints nothing")
    if problems:
        raise PlanError(problems)
    return name, strokes

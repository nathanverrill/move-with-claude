"""Convert v1 stroke plans (the format the baseline generator writes) into a PAL document.

    python3 tools/pal/v1_to_pal.py --title "..." --size 600x450 --ground naples-yellow/titanium-white:0.5 \
        baseline/squirrel/plans/p1 ... p6 > baseline/squirrel/squirrel.pal.json

Each plan file is one pass; its name is the pass ID. v1 lines: `# name`, `brush COLOUR SIZE [OPACITY]
[round|flat|dry|glaze]`, `stroke x y x y ...`, `dab x y ...`, `wash x y w h`. Colours and mixes are
resolved exactly as v1 did (tag v1-poc, painter/plan.py), so the colours do not change.

v1 COMPATIBILITY RULE, for fills only: v1 painted a `wash` as rows of brushstrokes about half a
brush apart, so its opacity applied to each row and every point got about two coats. PAL's
opacity is the coverage the finished mark should achieve, so a v1 wash at opacity a becomes a fill
at 1 - (1 - a)^2. This assumes two uniform, overlapping coats, which is how v1's renderer behaved.
It is not a model of real paint, pigment or brush pressure, and nothing outside this converter
should use it.
"""

import argparse
import json
import sys
from pathlib import Path

PIGMENTS = {  # v1's pigment names and colours
    "titanium-white": "#f4f1ea", "naples-yellow": "#f0d9a0", "cadmium-yellow": "#f2c230",
    "yellow-ochre": "#c89a3c", "cadmium-orange": "#e57b28", "cadmium-red": "#c8312b",
    "alizarin": "#8e1f2f", "rose": "#d77a8c", "violet": "#5b3f8c", "ultramarine": "#2a3f9d",
    "cobalt-blue": "#1f5fae", "cerulean": "#3d8fc6", "prussian-blue": "#1d3448",
    "viridian": "#2e7d6b", "sap-green": "#4f6b2a", "burnt-sienna": "#8a4a2b",
    "raw-umber": "#5d4a36", "burnt-umber": "#4a3326", "payne-grey": "#3e4a54", "ivory-black": "#1c1b1a",
}


def paint(text):
    """v1 colour text -> PAL paint: its colour and, for pigments and mixes, a recipe."""
    if "/" in text:  # 'a/b' is half and half, 'a/b:t' is t of b
        a, _, rest = text.partition("/")
        b, _, t = rest.partition(":")
        t = float(t) if t else 0.5
        ca, cb = paint(a)["color"], paint(b)["color"]
        rgb = [round(int(ca[i:i + 2], 16) * (1 - t) + int(cb[i:i + 2], 16) * t) for i in (1, 3, 5)]
        return {"color": "#" + "".join(f"{v:02x}" for v in rgb),
                "recipe": [{"pigment": a, "parts": round(1 - t, 4)}, {"pigment": b, "parts": t}]}
    if text.lower() in PIGMENTS:
        return {"color": PIGMENTS[text.lower()], "recipe": [{"pigment": text.lower(), "parts": 1}]}
    h = text.lower()
    if len(h) == 4:
        h = "#" + "".join(c * 2 for c in h[1:])
    return {"color": h}


def convert(files, title, width, height, ground):
    doc = {"pal": "1.0", "title": title, "canvas": {"width": width, "height": height, "ground": paint(ground)["color"]},
           "paints": {}, "brushes": {}, "passes": []}
    for f in files:
        pass_id = Path(f).name
        p = {"id": pass_id, "strokes": []}
        brush = None
        for raw in Path(f).read_text().splitlines():
            words = raw.split()
            if not words:
                continue
            if words[0].startswith("#"):
                p.setdefault("name", raw.lstrip("#").strip())
                continue
            op, args = words[0], words[1:]
            if op == "brush":
                kind, opacity = "round", 0.9
                for a in args[2:]:
                    if a in ("round", "flat", "dry", "glaze"):
                        kind = a
                    else:
                        opacity = float(a)
                size = float(args[1])
                bid = f"{'flat' if kind == 'flat' else 'round'}-{size:g}"
                doc["brushes"][bid] = {"shape": "flat" if kind == "flat" else "round", "size": size}
                doc["paints"].setdefault(args[0], paint(args[0]))
                brush = {"paint": args[0], "brush": bid, "opacity": opacity,
                         "technique": kind if kind in ("dry", "glaze") else "normal"}
                continue
            nums = [float(a) for a in args]
            if op == "stroke":
                shapes = [{"type": "stroke", "path": [nums[i:i + 2] for i in range(0, len(nums), 2)]}]
            elif op == "dab":
                shapes = [{"type": "dab", "at": nums[i:i + 2]} for i in range(0, len(nums), 2)]
            elif op == "wash":  # v1 compatibility rule: two coats (see above)
                shapes = [{"type": "fill", "area": dict(zip(("x", "y", "width", "height"), nums)),
                           "opacity": round(1 - (1 - brush["opacity"]) ** 2, 4)}]
            else:
                sys.exit(f"{f}: unknown v1 instruction {op!r}")
            for s in shapes:
                p["strokes"].append({"id": f"{pass_id}.{len(p['strokes']) + 1}", "type": s.pop("type"), **{**brush, **s}})
        doc["passes"].append(p)
    return doc


def dump(doc):
    """JSON with one stroke per line, so a diff shows which strokes changed."""
    head = {k: v for k, v in doc.items() if k != "passes"}
    out = json.dumps(head, indent=1)[:-2] + ',\n "passes": [\n'
    for i, p in enumerate(doc["passes"]):
        meta = {k: v for k, v in p.items() if k != "strokes"}
        out += "  " + json.dumps(meta)[:-1] + ', "strokes": [\n'
        out += ",\n".join("   " + json.dumps(s) for s in p["strokes"])
        out += "\n  ]}" + ("," if i < len(doc["passes"]) - 1 else "") + "\n"
    return out + " ]\n}\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--title", default="")
    ap.add_argument("--size", default="600x450")
    ap.add_argument("--ground", default="#efe9dc")
    a = ap.parse_args()
    w, h = (int(float(v)) if float(v).is_integer() else float(v) for v in a.size.split("x"))
    sys.stdout.write(dump(convert(a.files, a.title, w, h, a.ground)))

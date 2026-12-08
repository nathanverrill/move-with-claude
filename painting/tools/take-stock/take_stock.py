"""Take stock: the current painting in, what fresh eyes saw out. For each way of looking listed in
the take-stock skill (WAYS), it transforms the whole painting, shows that one view to a reviewer who
sees nothing else, and maps what the reviewer saw back onto the painting. All the ways run at once;
the painting is never changed.

    python3 tools/take-stock/take_stock.py <painting.png> <out.stock.json> [--pal <painting.pal.json>] [--model opus]

With --pal, it also reads how the painting is described (too_exact.py): where it is written more
like a machine than a hand. That is code, not a reviewer: instant and free.

Run from painting/ on the host: each transform runs in the preview container (views.py, painting in
on stdin, view out on stdout, nothing written to disk), and each reviewer is Claude Code (`claude -p`,
the signed-in account).

Each reviewer gets one image and the short prompt below, and nothing else: a system prompt of one
line, no tools, no project files or settings, no memory, no earlier critique and no brief. It is told
only how its view is shown, never what the painting is meant to be or what to look for, so it reports
what is there, not what was intended. It answers with notes: an issue or a strength, and where (x, y
as shares of the image it saw).

The notes are mapped back to the painting and grouped by place (within NEAR of each other). A group
seen in a changed view but not in the fresh one is a discovery: something the plain look missed.
Comparing the stock with the intent, and deciding what to change, is the painter's job, not this one's.
"""

import argparse

from too_exact import too_exact
import base64
import json
import math
import re
import struct
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

WAYS = Path(__file__).resolve().parents[2] / ".claude/skills/take-stock/SKILL.md"
TILT = 15.0                                   # degrees, counterclockwise, as the skill tells the reviewer
NEAR = 0.12                                   # notes this close (as a share of the painting) are one place
SYSTEM = "You are looking at a painting."
ASK = ("{shown}Look at this painting. Note what seems off and what works. For each note, say where it is "
       "as x and y, shares of this image's width and height from its top left. Then give your overall "
       "verdict in a sentence.")
NOTES = {"type": "object", "required": ["notes", "overall"], "properties": {"overall": {"type": "string"},
                                                                         "notes": {"type": "array", "items": {
    "type": "object", "required": ["kind", "x", "y", "what"],
    "properties": {"kind": {"enum": ["issue", "strength"]}, "x": {"type": "number"}, "y": {"type": "number"},
                   "what": {"type": "string"}}}}}}


def ways():
    """The ways of looking, from the skill's list: {name: (the view it uses, what its reviewer is told)}."""
    text = WAYS.read_text().split("## Ways of looking", 1)[1].split("\n## ", 1)[0]
    found = [re.match(r"- (\w+)(?: \((\w+)\))?:(.*)", line) for line in text.splitlines()]
    return {m[1]: (m[2] or m[1], (m[3].strip() + " ").lstrip()) for m in found if m}


def size(png):
    """A PNG's width and height, from its header."""
    return struct.unpack(">II", png[16:24])


def transform(painting, name):
    """One view of the painting (PNG bytes in, PNG bytes out), made in the preview container."""
    p = subprocess.run(["docker", "compose", "run", "--rm", "-T", "preview", "python3", "tools/take-stock/views.py",
                        name, str(TILT)], input=painting, capture_output=True)
    if p.returncode or not p.stdout.startswith(b"\x89PNG"):
        sys.exit(f"the {name} view failed: {p.stderr.decode()[-400:]}")
    return p.stdout


def look(view, shown, model):
    """One fresh reviewer, one view. Returns its answer (notes and an overall verdict) and what it cost."""
    return ask(view, ASK.format(shown=shown), NOTES, model)


def ask(png, text, schema, model):
    """One image and one question to a fresh Claude, and nothing else. Returns its answer (matching
    schema) and what it cost."""
    msg = {"type": "user", "message": {"role": "user", "content": [
        {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": base64.b64encode(png).decode()}},
        {"type": "text", "text": text}]}}
    with tempfile.TemporaryDirectory() as empty:  # an empty folder: no project files to pick up
        p = subprocess.run(["claude", "-p", "--model", model, "--system-prompt", SYSTEM, "--tools", "",
                            "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence",
                            "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
                            "--json-schema", json.dumps(schema)],
                           input=json.dumps(msg) + "\n", capture_output=True, text=True, cwd=empty, timeout=600)
    result = next((d for d in map(json.loads, p.stdout.splitlines()) if d.get("type") == "result"), None)
    if not result or result.get("is_error") or not result.get("structured_output"):
        sys.exit(f"a reviewer failed: {(result or {}).get('result') or p.stderr[-400:]}")
    return result["structured_output"], result.get("total_cost_usd", 0.0)


def to_painting(name, x, y, painting_size, view_size):
    """A point in a view (shares of the view) as a point in the painting (shares of the painting)."""
    if name == "flip":
        return 1 - x, y
    if name == "tilt":                            # undo the turn about the centre, in pixels
        (w, h), (w2, h2), a = painting_size, view_size, math.radians(TILT)
        u, v = x * w2 - w2 / 2, y * h2 - h2 / 2
        return (u * math.cos(a) - v * math.sin(a) + w / 2) / w, (u * math.sin(a) + v * math.cos(a) + h / 2) / h
    return x, y


def view_and_look(painting, name, how, shown, model):
    """Change how the painting is seen, look, and say where each note is on the painting."""
    view = transform(painting, how)
    answer, usd = look(view, shown, model)
    for n in answer["notes"]:
        n["x"], n["y"] = (round(v, 3) for v in to_painting(how, n["x"], n["y"], size(painting), size(view)))
        n["view"] = name
    return answer["notes"], answer["overall"], usd


def group(notes):
    """Notes of one kind within NEAR of a group's centre join it. Returns the groups, most-seen first."""
    groups = []
    for n in notes:
        g = next((g for g in groups if g["kind"] == n["kind"] and math.dist((g["x"], g["y"]), (n["x"], n["y"])) < NEAR), None)
        if g is None:
            g = {"kind": n["kind"], "x": n["x"], "y": n["y"], "notes": []}
            groups.append(g)
        g["notes"].append({"view": n["view"], "what": n["what"]})
        k = len(g["notes"])
        g["x"], g["y"] = g["x"] + (n["x"] - g["x"]) / k, g["y"] + (n["y"] - g["y"]) / k
    for g in groups:
        g["views"] = sorted({n["view"] for n in g["notes"]})
        g["discovery"] = "fresh" not in g["views"]
        g["x"], g["y"] = round(g["x"], 3), round(g["y"], 3)
    return sorted(groups, key=lambda g: (g["kind"] != "issue", -len(g["views"])))


def take_stock(painting, model="opus"):
    """Take stock of the whole painting (PNG bytes): every way of looking at once. Returns every
    view's notes, and the notes grouped by place."""
    w = ways()
    with ThreadPoolExecutor(len(w)) as pool:      # all at once, none sees another's answer
        answers = list(pool.map(lambda name: view_and_look(painting, name, *w[name], model), w))
    notes = [n for seen, _, _ in answers for n in seen]
    return {"model": model, "views": list(w), "overall": {name: o for name, (_, o, _) in zip(w, answers)},
            "notes": notes, "groups": group(notes), "cost_usd": round(sum(usd for _, _, usd in answers), 4)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("painting")
    ap.add_argument("out")
    ap.add_argument("--model", default="opus")
    ap.add_argument("--pal", help="the painting's PAL (before realize), to check how exactly it is described")
    a = ap.parse_args()
    stock = {"painting": a.painting, **take_stock(open(a.painting, "rb").read(), a.model)}
    if a.pal:
        stock["too_exact"] = too_exact(json.load(open(a.pal)))
    open(a.out, "w").write(json.dumps(stock, indent=1))
    issues = [g for g in stock["groups"] if g["kind"] == "issue"]
    print(f"{len(stock['notes'])} notes from {len(stock['views'])} views; {len(issues)} places with issues, "
          f"{sum(g['discovery'] for g in issues)} found only in changed views; ${stock['cost_usd']:.2f}. {a.out}")
    for pid, signs in stock.get("too_exact", {}).items():
        print(f"  too exact, {pid}: " + "; ".join(signs))
    if "slop" in stock["overall"]:
        print(f"  AI slop? {stock['overall']['slop']}")
    for g in issues:
        print(f"  ({g['x']:.2f}, {g['y']:.2f}) {'+'.join(g['views'])}{'  [discovery]' if g['discovery'] else ''}: "
              f"{g['notes'][0]['what']}")

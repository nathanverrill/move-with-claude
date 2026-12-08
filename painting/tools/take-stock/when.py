"""When to take stock: when an intention is complete. A painter steps back after finishing something
that means something (the trunk and limbs, the foliage, the light), not every so many strokes.

    docker compose run --rm preview python3 tools/take-stock/when.py <in.pal.json> <out.pauses.json> \\
        [--execution <run.execution.json>] [--render <dir>]
    docker compose run --rm preview python3 tools/take-stock/when.py <in.pal.json> --at N [N ...] --render <dir>

In PAL a pass is one intention, named for what it sets out to do, with an optional `check` (what
completing it means, in words). This pauses at the end of every pass, so ten strokes that set the
tree's silhouette get a look, and a thousand strokes of leaves get one. A pass the robot got wrong
(with --execution) is a pause too. With --render, the painting at each pause is written as a PNG to
take stock of; with --at, the painting after each of those numbers of strokes is.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "preview"))
from render import render  # noqa: E402

def upto(doc, n):
    """The painting after its first n strokes."""
    d, left = dict(doc), n
    d["passes"] = []
    for p in doc["passes"]:
        if left > 0:
            d["passes"].append({**p, "strokes": p["strokes"][:left]})
        left -= len(p["strokes"])
    return d


def pauses(doc, execution=None):
    failed = set()
    if execution:
        failed = {s["stroke"] for s in execution["strokes"] if not s["touched"] or s["contact_fraction"] < 0.9}
        failed |= {f["stroke"] for f in execution["failures"] if "stroke" in f}
    out, n = [], 0
    for p in doc["passes"]:
        n += len(p["strokes"])
        went_wrong = sum(s["id"] in failed for s in p["strokes"])
        out.append({"after": n, "pass": p["id"], "intent": p.get("name", p["id"]), "check": p.get("check", ""),
                    **({"went_wrong": f"{went_wrong} strokes did not go as planned"} if went_wrong else {})})
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pal")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--execution")
    ap.add_argument("--render", help="write the painting so far at each pause, as a PNG, to this folder")
    ap.add_argument("--at", type=int, nargs="+", help="only render the painting after these numbers of strokes")
    a = ap.parse_args()
    doc = json.load(open(a.pal))
    if a.render:
        Path(a.render).mkdir(parents=True, exist_ok=True)
    if a.at:
        for n in a.at:
            render(upto(doc, n), 1.0)[0].write_to_png(str(Path(a.render) / f"after-{n:05d}.png"))
        print(f"rendered {len(a.at)} paintings so far in {a.render}")
        sys.exit()
    found = pauses(doc, json.load(open(a.execution)) if a.execution else None)
    Path(a.out).write_text(json.dumps({"pal": a.pal, "pauses": found}, indent=1))
    for p in found:
        print(f"  after stroke {p['after']:>5}, {p['intent']!r} done"
              + (f", checking {p['check']}" if p["check"] else "") + (f" ({p['went_wrong']})" if "went_wrong" in p else ""))
        if a.render:
            render(upto(doc, p["after"]), 1.0)[0].write_to_png(str(Path(a.render) / f"after-{p['after']:05d}.png"))
    print(f"{len(found)} pauses in {len(doc['passes'])} intentions. {a.out}")

"""When to take stock: walk through a painting stroke by stroke, as it is painted, and say where a
painter would stop and look.

    docker compose run --rm preview python3 tools/take-stock/when.py <in.pal.json> <out.pauses.json> \\
        [--execution <run.execution.json>] [--render <dir>]
    docker compose run --rm preview python3 tools/take-stock/when.py <in.pal.json> --at N [N ...] --render <dir>

A painter doesn't stop every N strokes. They stop when looking again is worth more than painting on.
At each decision point (every CHUNK strokes, and at the end of every pass) this scores the value of
looking from what can be observed, and pauses when it is more than the cost of pausing:

    value = sum of WEIGHTS[signal] * signal (each 0 to 1);  pause when value > COST

The signals:
- milestone:   a pass (a layer: block-in, masses, edges...) has just been finished
- scale:       the next strokes are much smaller than the last (broad to fine): check the whole first
- stalling:    each stroke now changes the picture far less than earlier in the pass (diminishing returns)
- unexpected:  the robot did not do what was planned here (from an execution result, if given)
- changed:     how much the picture has changed since the last look (mean change per pixel, as a
               share of CHANGED); there is more to learn from looking when more is new
- uncertainty: not observed yet. A scripted generator has none; a painter agent could report it.

The weights and the cost are guesses, not fitted to painters or tested: what makes a pause worth
it is the question to answer by measuring, with take_stock.py at these pauses against fixed and
random ones. With --render, each pause's painting so far is written as a PNG to take stock of;
with --at, the painting after each of those numbers of strokes is, and no pauses are chosen.
"""

import argparse
import copy
import json
import statistics
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "preview"))
from render import render  # noqa: E402

CHUNK, CHANGED = 100, 20.0                      # strokes between decision points; change (0-255) that makes a look due
WEIGHTS = {"milestone": 0.4, "scale": 0.4, "stalling": 0.3, "unexpected": 0.6, "changed": 0.4, "uncertainty": 0.4}
COST = 0.45
SMALL_PX = 0.4                                  # px per mm for measuring change: a 240 px wide painting


def upto(doc, n):
    """The painting after its first n strokes."""
    d, left = copy.deepcopy(doc), n
    for p in d["passes"]:
        p["strokes"], left = p["strokes"][:max(left, 0)], left - len(p["strokes"])
    d["passes"] = [p for p in d["passes"] if p["strokes"]]
    return d


def picture(doc, px_per_mm=SMALL_PX):
    s, _ = render(doc, px_per_mm)
    return np.ndarray((s.get_height(), s.get_stride() // 4, 4), np.uint8, s.get_data())[:, :s.get_width(), :3].astype(float)


def pauses(doc, execution=None):
    strokes = [(p["id"], s) for p in doc["passes"] for s in p["strokes"]]
    size = [doc["brushes"][s["brush"]]["size"] for _, s in strokes]
    pass_end = {i + 1 for i in range(len(strokes)) if i + 1 == len(strokes) or strokes[i + 1][0] != strokes[i][0]}
    failed = set()
    if execution:
        failed = {s["stroke"] for s in execution["strokes"] if not s["touched"] or s["contact_fraction"] < 0.9}
        failed |= {f["stroke"] for f in execution["failures"] if "stroke" in f}
    points = sorted(set(range(CHUNK, len(strokes), CHUNK)) | pass_end)

    out, last, before = [], 0, picture(upto(doc, 0))
    looked = before                              # the picture at the last pause
    rates = []                                   # change per stroke at each point in the current pass
    for n in points:
        now = picture(upto(doc, n))
        rate = float(np.abs(now - before).mean()) / (n - last)
        rates.append(rate)
        nxt, prev = size[n:n + CHUNK], size[max(0, n - CHUNK):n]
        done = strokes[last:n]
        s = {"milestone": 1.0 if n in pass_end else 0.0,
             "scale": max(0.0, 1 - statistics.median(nxt) / statistics.median(prev)) if nxt else 0.0,
             "stalling": max(0.0, 1 - rate / max(rates)) if len(rates) >= 3 else 0.0,
             "unexpected": sum(s["id"] in failed for _, s in done) / len(done),
             "changed": min(1.0, float(np.abs(now - looked).mean()) / CHANGED),
             "uncertainty": 0.0}
        value = sum(WEIGHTS[k] * v for k, v in s.items())
        out.append({"after": n, "stroke": strokes[n - 1][1]["id"], "pass": strokes[n - 1][0], "value": round(value, 3),
                    "pause": value > COST, "signals": {k: round(v, 2) for k, v in s.items() if v}})
        if value > COST:
            looked = now
        if n in pass_end:
            rates = []
        last, before = n, now
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pal")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--at", type=int, nargs="+", help="only render the painting after these numbers of strokes")
    ap.add_argument("--execution")
    ap.add_argument("--render", help="write the painting so far at each pause, as a PNG, to this folder")
    a = ap.parse_args()
    doc = json.load(open(a.pal))
    if a.at:
        Path(a.render).mkdir(parents=True, exist_ok=True)
        for n in a.at:
            render(upto(doc, n), 1.0)[0].write_to_png(str(Path(a.render) / f"after-{n:05d}.png"))
        print(f"rendered {len(a.at)} paintings so far in {a.render}")
        sys.exit()
    points = pauses(doc, json.load(open(a.execution)) if a.execution else None)
    Path(a.out).write_text(json.dumps({"pal": a.pal, "weights": WEIGHTS, "cost": COST, "points": points}, indent=1))
    chosen = [p for p in points if p["pause"]]
    for p in chosen:
        why = ", ".join(f"{k} {v:g}" for k, v in sorted(p["signals"].items(), key=lambda kv: -WEIGHTS[kv[0]] * kv[1]))
        print(f"  pause after stroke {p['after']:>5} ({p['stroke']}, pass {p['pass']}): value {p['value']:.2f}: {why}")
        if a.render:
            Path(a.render).mkdir(parents=True, exist_ok=True)
            s, _ = render(upto(doc, p["after"]), 1.0)
            s.write_to_png(str(Path(a.render) / f"after-{p['after']:05d}.png"))
    print(f"{len(chosen)} pauses in {sum(len(p['strokes']) for p in doc['passes'])} strokes "
          f"({len(points)} decision points). {a.out}")

"""Are when.py's pauses better than pausing at fixed intervals or at random? An experiment.

    python3 tools/take-stock/compare_pauses.py <in.pal.json> <out_dir> [--runs 2] [--model opus]

Run from painting/ on the host. Three schedules, each with as many pauses as when.py chose (one
per completed intention) (the end
of the painting excluded, as every schedule has it): when.py's, evenly spaced, and random (seeded).
At each pause it takes stock of the painting so far, RUNS times (reviewers vary from run to run).

The squirrel is a fixed script, so nothing is corrected at a pause; instead this measures what a
pause is for, catching problems early. A separate judge, shown only the finished painting and never
the schedule, says for each issue found at a pause whether it is still true at the end.
- persistent: an issue still in the finished painting, so worth catching then;
- passing:    an issue the rest of the painting resolved (often just "unfinished"), so a look wasted;
- head start: for each persistent issue (counted once per place, at its first sighting), the share
  of the painting still to come when it was seen. Sum it: more, earlier, is better.
"""

import argparse
import json
import math
import random
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import take_stock as ts

JUDGE = ("These are notes someone made about an earlier stage of this painting, each with where it is "
         "(x, y as shares of the width and height from the top left). For each, say whether it is still "
         "true of this painting.\n\n{notes}")
VERDICTS = {"type": "object", "required": ["verdicts"], "properties": {"verdicts": {"type": "array", "items": {
    "type": "object", "required": ["note", "still_true"],
    "properties": {"note": {"type": "integer"}, "still_true": {"type": "boolean"}}}}}}


def schedules(pal_path, total, out):
    """when.py's pauses, and fixed and random schedules with as many."""
    subprocess.run(["docker", "compose", "run", "--rm", "preview", "python3", "tools/take-stock/when.py", pal_path,
                    str(out / "pauses.json")], check=True, capture_output=True)
    chosen = [p["after"] for p in json.loads((out / "pauses.json").read_text())["pauses"] if p["after"] < total]
    k = len(chosen)
    return {"when": chosen, "fixed": [round(total * (i + 1) / (k + 1)) for i in range(k)],
            "random": sorted(random.Random(7).sample(range(100, total - 100), k))}


def judge(final, issues, model):
    """Which of these issues are still true of the finished painting."""
    listing = "\n".join(f"{i}. at ({g['x']:.2f}, {g['y']:.2f}): {g['notes'][0]['what']}" for i, g in enumerate(issues))
    answer, usd = ts.ask(final, JUDGE.format(notes=listing), VERDICTS, model)
    true = {v["note"] for v in answer["verdicts"] if v["still_true"]}
    return [i in true for i in range(len(issues))], usd


def score(points, stocks, total):
    """One schedule's score in one run, from the judged issues found at each of its pauses."""
    seen, persistent, passing, head = [], 0, 0, 0.0
    for n in points:
        for g, still in stocks[n]:
            if not still:
                passing += 1
                continue
            persistent += 1
            if not any(math.dist((g["x"], g["y"]), p) < ts.NEAR for p in seen):   # first sighting of this place
                seen.append((g["x"], g["y"]))
                head += (total - n) / total
    return {"issues": persistent + passing, "persistent": persistent, "passing": passing,
            "places": len(seen), "head_start": round(head, 2)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pal")
    ap.add_argument("out")
    ap.add_argument("--runs", type=int, default=2)
    ap.add_argument("--model", default="opus")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    total = sum(len(p["strokes"]) for p in json.load(open(a.pal))["passes"])
    plan = schedules(a.pal, total, out)
    points = sorted({n for pts in plan.values() for n in pts} | {total})
    subprocess.run(["docker", "compose", "run", "--rm", "preview", "python3", "tools/take-stock/when.py", a.pal,
                    "--at", *map(str, points), "--render", str(out)], check=True, capture_output=True)
    final = (out / f"after-{total:05d}.png").read_bytes()

    def stock_and_judge(job):
        n, run = job
        stock = ts.take_stock((out / f"after-{n:05d}.png").read_bytes(), a.model)
        issues = [g for g in stock["groups"] if g["kind"] == "issue"]
        verdicts, usd = judge(final, issues, a.model) if issues else ([], 0.0)
        return n, run, stock, issues, verdicts, stock["cost_usd"] + usd

    jobs = [(n, r) for r in range(a.runs) for n in points if n != total]
    with ThreadPoolExecutor(3) as pool:
        done = list(pool.map(stock_and_judge, jobs))
    stocks = {r: {} for r in range(a.runs)}
    for n, run, stock, issues, verdicts, _ in done:
        stocks[run][n] = list(zip(issues, verdicts))
    results = {name: [score(pts, stocks[r], total) for r in range(a.runs)] for name, pts in plan.items()}
    cost = sum(d[-1] for d in done)
    (out / "comparison.json").write_text(json.dumps({"pal": a.pal, "total_strokes": total, "schedules": plan,
        "results": results, "cost_usd": round(cost, 2),
        "stocks": [{"after": n, "run": r, "issues": [{**g, "still_true": v} for g, v in zip(i, ver)]}
                   for n, r, _, i, ver, _ in done]}, indent=1))
    print(f"{len(jobs)} looks at {len(points) - 1} points, {a.runs} runs, ${cost:.2f}. Per schedule, per run:")
    for name, pts in plan.items():
        print(f"  {name:<7} pauses after {pts}")
        for r, s in enumerate(results[name]):
            print(f"          run {r}: {s['issues']} issues, {s['persistent']} persistent in {s['places']} places, "
                  f"{s['passing']} passing; head start {s['head_start']}")

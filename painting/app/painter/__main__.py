"""Move with Claude painter CLI. Claude Code runs it from painting/ (its settings put
app/ on PYTHONPATH); from a terminal, run it inside painting/app/.

    python3 -m painter start                      # start the canvas server and open the page
    python3 -m painter new --size 600x450 --ground naples-yellow --title "Harbour at dawn"
    python3 -m painter paint - --say "the sky" <<'EOF'
    # sky
    brush cerulean/titanium-white:0.4 40 0.8 flat
    wash 0 0 600 180
    EOF
    python3 -m painter paint paintings/<name>/plans/p1 paintings/<name>/plans/p2   # several passes
    python3 -m painter perform paintings/<name>/plans/p6 --speed 10   # watch an arm paint it
    python3 -m painter look                       # a picture of the canvas: out/canvas.png
    python3 -m painter undo                       # take the last pass away
    python3 -m painter list                       # the passes so far
    python3 -m painter status start "<what was asked>" --doing "blocking in"
    python3 -m painter status doing "glazing the shadows"
    python3 -m painter status done "<the answer in a sentence>"
    python3 -m painter palette                    # the pigments
    python3 -m painter stop
"""

import argparse
import json
import os
import sys
import webbrowser

from . import DEFAULT_PORT, OUT, plan
from .client import ServerError, call, compose, ensure_running, health, url


def cmd_start(a):
    started = ensure_running()
    if a.three_d:
        compose("--profile", "3d", "up", "-d", "--build", "sim")
        print("3D view (MuJoCo) at http://localhost:8771/stream: choose 3D beside Play on the page.")
    h = health() or {}
    if a.open and not h.get("viewer"):
        webbrowser.open(url("/"))
    s = call("/api/summary")
    c = s["canvas"]
    print(f"Canvas {'started' if started else 'is up'} at {url('/')}: {c['width']:g} x {c['height']:g} mm, "
          f"{len(s['passes'])} passes.")
    print("Put the browser on the left and Claude Code on the right; drag the eye-level line to your prompt.")


def cmd_serve(a):
    from .server import serve
    serve(a.port, a.host)


def cmd_stop(a):
    compose("--profile", "3d", "down")
    print("Stopped the canvas server.")


def cmd_new(a):
    ensure_running()
    width = height = None
    if a.size:
        try:
            width, height = (float(v) for v in a.size.lower().split("x"))
        except ValueError:
            sys.exit("--size is WIDTHxHEIGHT in millimetres, e.g. 600x450")
        if not (50 <= width <= 3000 and 50 <= height <= 3000):
            sys.exit("--size: each side is between 50 and 3000 mm")
    if a.ground:
        try:
            plan.color(a.ground)
        except ValueError as e:
            sys.exit(str(e))
    s = call("/api/new", {"width": width, "height": height, "ground": a.ground, "title": a.title or ""})
    c = s["canvas"]
    print(f"New canvas: {c['width']:g} x {c['height']:g} mm, ground {c['ground']}. The old one is in out/history/.")


def cmd_paint(a):
    ensure_running()
    if a.file == ["-"]:
        sources = [("stdin", sys.stdin.read())]
    else:
        sources = [(f, open(f).read()) for f in a.file]
    c = call("/api/summary")["canvas"]
    plans = []
    for src, text in sources:  # check every plan before painting any
        try:
            plans.append(plan.parse(text, c["width"], c["height"]))
        except plan.PlanError as e:
            sys.exit(f"Nothing painted; {src}:\n  " + "\n  ".join(e.problems))
    for name, strokes in plans:
        r = call("/api/pass", {"name": name, "strokes": strokes, "say": a.say or ""})
        print(f"Painted pass {r['n']} '{r['name']}': {r['strokes']} strokes.")
    if not r["viewer"]:
        print(f"The page is not open, so no one sees it: python3 -m painter start (or open {url('/')}).")


def cmd_perform(a):
    """Turn plans into a motion path, save it, and show an arm painting it on the page."""
    from . import motion
    ensure_running()
    c = call("/api/summary")["canvas"]
    strokes = []
    for f in a.file:
        try:
            strokes += plan.parse(open(f).read(), c["width"], c["height"])[1]
        except plan.PlanError as e:
            sys.exit(f"{f}:\n  " + "\n  ".join(e.problems))
    wells = motion.palette(strokes)
    moves = motion.path(strokes, wells)
    out = a.out or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(a.file[0]))), "motion.json")
    with open(out, "w") as fh:
        json.dump({"units": "mm, seconds; z is height above the canvas", "palette": wells, "moves": moves}, fh)
    r = call("/api/perform", {"moves": moves, "speed": a.speed, "palette": wells,
                              "name": ", ".join(os.path.basename(f) for f in a.file)})
    secs = moves[-1]["t"]
    print(f"Motion path: {len(moves)} moves, {len(wells)} colours on the palette, "
          f"{secs / 60:.1f} minutes at arm speed, saved to {out}.")
    print(f"Playing at {a.speed:g}x: about {secs / a.speed / 60:.1f} minutes." if r["viewer"]
          else f"The page is not open: python3 -m painter start (or open {url('/')}).")


def cmd_undo(a):
    r = call("/api/undo", {})
    u = r["undone"]
    print(f"Took away pass {u['n']} '{u['name']}' ({u['strokes']} strokes)." if u else "Nothing to undo.")


def cmd_list(a):
    s = call("/api/summary")
    c = s["canvas"]
    print(f"Canvas {c['width']:g} x {c['height']:g} mm, ground {c['ground']}" + (f": {c['title']}" if c["title"] else ""))
    for p in s["passes"]:
        print(f"  {p['n']:>3}  {p['name']}  ({p['strokes']} strokes)" + (f"  \"{p['say']}\"" if p["say"] else ""))
    if not s["passes"]:
        print("  (blank)")


def cmd_look(a):
    try:
        r = call("/api/snapshot", {}, timeout=40)
    except ServerError as e:
        sys.exit(f"No picture: {e}. Open {url('/')} and try again.")
    print(f"Saved the canvas as {OUT / 'canvas.png'}. Read it to see what is painted.")


def cmd_status(a):
    if a.what == "start":
        call("/api/status", {"request": a.text or ""})
        if a.doing:
            call("/api/status", {"doing": a.doing})
    elif a.what == "doing":
        call("/api/status", {"doing": a.text or ""})
    elif a.what == "done":
        call("/api/status", {"done": a.text or ""})
    elif a.what == "end":
        if health():
            call("/api/status", {"end": True})
        return
    print("Label updated.")


def cmd_heard(a):
    """UserPromptSubmit hook: show the request on the wall label. Never fails, prints nothing."""
    try:
        prompt = json.load(sys.stdin).get("prompt", "").strip()
        if prompt and health():
            call("/api/status", {"request": prompt[:240]}, timeout=2)
            call("/api/status", {"doing": "Thinking"}, timeout=2)
    except Exception:
        pass


def cmd_palette(a):
    for name, hexv in plan.PALETTE.items():
        print(f"  {name:<16} {hexv}")
    print("Mix two with a/b (half and half) or a/b:0.25 (a quarter of b).")


def main(argv=None):
    p = argparse.ArgumentParser(prog="painter", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("start", help="start the canvas server and open the page")
    s.add_argument("--no-open", dest="open", action="store_false", help="do not open the browser")
    s.add_argument("--3d", dest="three_d", action="store_true", help="also start the 3D view (MuJoCo, in Docker)")
    s.set_defaults(fn=cmd_start)

    s = sub.add_parser("serve", help="run the canvas server in the foreground")
    s.add_argument("--port", type=int, default=DEFAULT_PORT)
    s.add_argument("--host", default="127.0.0.1", help="0.0.0.0 inside the container")
    s.set_defaults(fn=cmd_serve)

    sub.add_parser("stop", help="stop the canvas server").set_defaults(fn=cmd_stop)


    s = sub.add_parser("new", help="a fresh canvas (the old one goes to out/history/)")
    s.add_argument("--size", help="WIDTHxHEIGHT in mm, default 600x450")
    s.add_argument("--ground", help="the ground colour, default a warm off-white")
    s.add_argument("--title", help="the title on the wall label")
    s.set_defaults(fn=cmd_new)

    s = sub.add_parser("paint", help="paint a pass from each stroke plan, in order (files, or - for stdin)")
    s.add_argument("file", nargs="+")
    s.add_argument("--say", help="the words of the request this pass is for")
    s.set_defaults(fn=cmd_paint)

    s = sub.add_parser("perform", help="turn plans into a motion path and watch an arm paint it")
    s.add_argument("file", nargs="+")
    s.add_argument("--speed", type=float, default=10, help="playback speed, times real arm speed (default 10)")
    s.add_argument("--out", help="where to save the motion path (default: motion.json in the painting's folder)")
    s.set_defaults(fn=cmd_perform)

    sub.add_parser("undo", help="take away the last pass").set_defaults(fn=cmd_undo)
    sub.add_parser("list", help="the passes so far").set_defaults(fn=cmd_list)
    sub.add_parser("look", help="save a picture of the canvas to out/canvas.png").set_defaults(fn=cmd_look)

    s = sub.add_parser("status", help="the wall label beside the canvas")
    s.add_argument("what", choices=["start", "doing", "done", "end"])
    s.add_argument("text", nargs="?")
    s.add_argument("--doing")
    s.set_defaults(fn=cmd_status)

    sub.add_parser("heard", help="(prompt hook) show the request on the label").set_defaults(fn=cmd_heard)
    sub.add_parser("palette", help="the pigment names").set_defaults(fn=cmd_palette)

    a = p.parse_args(argv)
    try:
        a.fn(a)
    except ServerError as e:
        sys.exit(f"{e}. Start it with: python3 -m painter start")


if __name__ == "__main__":
    main()

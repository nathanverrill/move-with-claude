"""Describe a picture; Claude paints it, then the arm paints it. A small web page on the local
network (never through ngrok: it makes Claude Code run commands on this computer).

    python3 tools/describe/app.py        # from painting/, on the host; then open http://<this computer>:9092

Press Paint, and in turn, each streamed to the page as it happens:
1. Claude Code (`claude -p`, the signed-in account) paints the description as the monet agent, intention
   by intention, taking stock after each. Only the project's settings are loaded, and anything not in
   ALLOWED that would need permission is refused (read-only commands always run);
2. the painting is realized, planned for the scanned whiteboard (STUDIO) and painted by the simulated
   Panda for its first UNTIL seconds;
3. the page shows the arm painting it in Rerun's viewer (the `share` service, port 9091).
One painting at a time. Everything it makes stays in the project: the painting in paintings/<name>/,
its renders and recording in out/describe/ and out/recordings/.
"""

import json
import re
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]            # painting/
PORT, UNTIL = 9092, 180
STUDIO = "/environment/capture/studios/whiteboard.studio.json"
ALLOWED = ["Read", "Write", "Edit", "Glob", "Grep", "Bash(docker compose run *)", "Bash(python3 tools/*)",
           "Bash(python3 paintings/*)", "Bash(mkdir *)", "Bash(ls *)"]
ASK = """Paint this, as your instructions say: {text}

Keep it to at most four intentions. Write the brief, the generator, the journal and the PAL in
paintings/{name}/ (the PAL as paintings/{name}/{name}.pal.json), and every render and stock file in
out/describe/{name}/. After each intention: realize it with seed 1, render it as
out/describe/{name}/after-<n>.png, and take stock of that render. Don't commit."""

events, lock = [], threading.Lock()                   # what has happened, for the page to follow
running = threading.Event()


def say(kind, text, **more):
    with lock:
        events.append({"n": len(events), "t": time.strftime("%H:%M:%S"), "kind": kind, "text": text, **more})


def step(cmd, label):
    """Run one stage; return its output, or say what went wrong."""
    say("step", label)
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"{label} failed: {(p.stderr or p.stdout)[-300:]}")
    return p.stdout


def paint(text, name):
    try:
        out = ROOT / "out/describe" / name
        out.mkdir(parents=True, exist_ok=True)
        say("step", f"Claude is painting “{text}” as the monet agent, intention by intention")
        claude = subprocess.Popen(
            ["claude", "-p", ASK.format(text=text, name=name), "--agent", "monet", "--setting-sources", "project",
             "--output-format", "stream-json", "--verbose", "--permission-mode", "dontAsk", "--allowedTools", *ALLOWED],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        shown = set()
        for line in claude.stdout:
            for png in sorted(out.glob("*.png")):     # each new render, as it appears
                if png.name not in shown:
                    shown.add(png.name)
                    say("image", png.stem, src=f"/image/{name}/{png.name}")
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            for block in (event.get("message") or {}).get("content", []) if event.get("type") == "assistant" else []:
                if block.get("type") == "text" and block["text"].strip():
                    say("claude", block["text"].strip()[:600])
                elif block.get("type") == "tool_use" and block.get("name") == "Bash":
                    say("tool", block["input"].get("description") or block["input"]["command"][:160])
            if event.get("type") == "result":
                say("claude", f"Done painting (${event.get('total_cost_usd', 0):.2f}).")
        claude.wait()
        pal = ROOT / "paintings" / name / f"{name}.pal.json"
        if not pal.exists():
            raise RuntimeError(f"Claude didn't write {pal.relative_to(ROOT)}")

        realized, toolpath = f"out/describe/{name}/{name}.realized.pal.json", f"out/describe/{name}/{name}.toolpath.json"
        step(["docker", "compose", "run", "--rm", "planner", "python", "tools/realize/realize.py",
              str(pal.relative_to(ROOT)), realized, "--seed", "1"], "Realizing the painting (each stroke within its freedom)")
        step(["docker", "compose", "run", "--rm", "planner", "python", "tools/planner/plan.py", realized, STUDIO, toolpath],
             "Planning the brush's motion for the whiteboard")
        rec = f"out/recordings/{name}.rrd"
        (ROOT / "out/recordings").mkdir(parents=True, exist_ok=True)
        result = step(["docker", "compose", "run", "--rm", "robot-panda", "python", "tools/robot-panda/run.py", toolpath,
                       f"out/describe/{name}/{name}.execution.json", rec, "--until", str(UNTIL)],
                      f"The Panda is painting it (the first {UNTIL} s), in MuJoCo")
        say("step", result.strip().splitlines()[-1])
        say("done", "The arm painted it: play it below.", recording=f"/recordings/{name}.rrd")
    except Exception as e:                            # noqa: BLE001 - every failure goes to the page
        say("error", str(e))
    finally:
        running.clear()


class Page(BaseHTTPRequestHandler):
    def send(self, body, kind, code=200):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self.send((Path(__file__).parent / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif self.path.startswith("/events?after="):  # what has happened since the page last asked
            after = int(self.path.split("=")[1] or -1)
            with lock:
                new = [e for e in events if e["n"] > after]
            self.send(json.dumps({"events": new, "running": running.is_set()}).encode(), "application/json")
        elif m := re.fullmatch(r"/image/([\w-]+)/([\w-]+\.png)", self.path):
            self.send((ROOT / "out/describe" / m[1] / m[2]).read_bytes(), "image/png")
        else:
            self.send(b"not found", "text/plain", 404)

    def do_POST(self):
        text = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["text"].strip()[:500]
        if not text or running.is_set():
            return self.send(b'{"ok": false}', "application/json", 409)
        running.set()
        name = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40] + time.strftime("-%H%M%S")
        threading.Thread(target=paint, args=(text, name), daemon=True).start()
        self.send(b'{"ok": true}', "application/json")

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    print(f"Open http://<this computer's address>:{PORT} on the local network (Ctrl-C to stop).")
    ThreadingHTTPServer(("0.0.0.0", PORT), Page).serve_forever()

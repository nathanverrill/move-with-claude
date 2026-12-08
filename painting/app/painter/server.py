"""The canvas server: serves the page, holds the state, and passes snapshots from
the page back to the command line. Listens on 127.0.0.1 only.

    GET  /                  the page
    GET  /state?after=V     the state, as soon as its version is above V (long poll)
    POST /api/new           {width, height, ground, title}
    POST /api/pass          {name, strokes, say}
    POST /api/undo
    POST /api/status        {request?, doing?, done?, end?}
    POST /api/snapshot      asks the page for a picture; answers when it is saved
    POST /snapshot.png?req=N   the page's picture
    POST /api/perform       {moves, speed, name}: the page plays it with the arm
    GET  /perform           the last motion path sent
    POST /api/shutdown

Requests from this computer may do anything. Requests that come through a tunnel
(ngrok sets X-Forwarded-For) or name another host are read-only: they can watch.
"""

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import OUT, WEB
from .state import State

POLL_SECONDS = 20
SNAP_SECONDS = 30
VIEWER_SECONDS = POLL_SECONDS + 5


class Canvas:
    def __init__(self, state_path=None, snapshot_path=None):
        self.state = State(state_path)
        self.snapshot_path = snapshot_path or OUT / "canvas.png"
        self.cond = threading.Condition()
        self.last_viewer = 0.0
        self.perform = {}  # the last motion path, kept in memory only

    def changed(self):
        self.cond.notify_all()


def make_handler(canvas):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, code, body, ctype="application/json"):
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def local(self):
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]")
            forwarded = any(h.lower().startswith(("x-forwarded", "ngrok")) for h in self.headers.keys())
            return host in ("localhost", "127.0.0.1", "::1") and not forwarded

        def body(self):
            n = int(self.headers.get("Content-Length") or 0)
            return self.rfile.read(n) if n else b""

        def do_GET(self):
            url = urlparse(self.path)
            if url.path in ("/", "/index.html"):
                return self.send(200, (WEB / "index.html").read_bytes(), "text/html; charset=utf-8")
            if url.path == "/health":
                return self.send(200, {"ok": True, "viewer": time.time() - canvas.last_viewer < VIEWER_SECONDS})
            if url.path == "/state":
                after = int(parse_qs(url.query).get("after", ["0"])[0])
                local = self.local()
                with canvas.cond:
                    if local:  # only a page on this computer answers snapshots
                        canvas.last_viewer = time.time()
                    canvas.cond.wait_for(lambda: canvas.state.data["version"] > after, POLL_SECONDS)
                    if local:
                        canvas.last_viewer = time.time()
                    page = int((WEB / "index.html").stat().st_mtime)  # the page reloads when this changes
                    return self.send(200, {**canvas.state.data, "local": local, "page": page})
            if url.path == "/perform":
                return self.send(200, canvas.perform)
            if url.path == "/api/summary":
                with canvas.cond:
                    return self.send(200, canvas.state.summary())
            self.send(404, {"error": "not found"})

        def do_POST(self):
            url = urlparse(self.path)
            if not self.local():
                return self.send(403, {"error": "read-only: only this computer can paint"})
            if url.path == "/snapshot.png":
                req = int(parse_qs(url.query).get("req", ["0"])[0])
                png = self.body()
                canvas.snapshot_path.parent.mkdir(parents=True, exist_ok=True)
                canvas.snapshot_path.write_bytes(png)
                with canvas.cond:
                    canvas.state.data["snap_done"] = max(canvas.state.data["snap_done"], req)
                    canvas.changed()
                return self.send(200, {"ok": True})
            try:
                args = json.loads(self.body() or b"{}")
            except ValueError:
                return self.send(400, {"error": "body is not JSON"})
            st = canvas.state
            with canvas.cond:
                if url.path == "/api/new":
                    st.new(args.get("width"), args.get("height"), args.get("ground"), args.get("title", ""))
                    reply = st.summary()
                elif url.path == "/api/pass":
                    p = st.add_pass(args.get("name"), args["strokes"], args.get("say", ""))
                    reply = {"n": p["n"], "name": p["name"], "strokes": len(p["strokes"]),
                             "viewer": time.time() - canvas.last_viewer < VIEWER_SECONDS}
                elif url.path == "/api/undo":
                    p = st.undo()
                    reply = {"undone": p and {"n": p["n"], "name": p["name"], "strokes": len(p["strokes"])}}
                elif url.path == "/api/status":
                    st.set_status(args.get("request"), args.get("doing"), args.get("done"), bool(args.get("end")))
                    reply = st.data["status"]
                elif url.path == "/api/snapshot":
                    if time.time() - canvas.last_viewer > VIEWER_SECONDS:
                        return self.send(409, {"error": "the canvas page is not open"})
                    st.data["snap_req"] += 1
                    req = st.data["snap_req"]
                    st.save()
                    canvas.changed()
                    ok = canvas.cond.wait_for(lambda: st.data["snap_done"] >= req, SNAP_SECONDS)
                    if not ok:
                        return self.send(504, {"error": "the page did not send a picture in time"})
                    reply = {"path": str(canvas.snapshot_path)}
                elif url.path == "/api/perform":
                    canvas.perform = args
                    st.data["palette"] = args.get("palette", [])  # small: kept, so the page always shows it
                    st.data["perform_speed"] = args.get("speed", 20)
                    st.data["perform_id"] = st.data.get("perform_id", 0) + 1
                    st.save()
                    reply = {"perform_id": st.data["perform_id"], "viewer": time.time() - canvas.last_viewer < VIEWER_SECONDS}
                elif url.path == "/api/shutdown":
                    self.send(200, {"ok": True})
                    threading.Thread(target=self.server.shutdown, daemon=True).start()
                    return
                else:
                    return self.send(404, {"error": "not found"})
                canvas.changed()
            self.send(200, reply)

    return Handler


def serve(port, host="127.0.0.1"):
    server = ThreadingHTTPServer((host, port), make_handler(Canvas()))
    server.daemon_threads = True
    try:
        server.serve_forever()
    finally:
        server.server_close()

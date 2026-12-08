import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from painter.server import Canvas, make_handler


class ServerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.canvas = Canvas(self.tmp / "canvas.json", self.tmp / "canvas.png")
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.canvas))
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    def call(self, path, body=None, raw=None):
        data = raw if raw is not None else (None if body is None else json.dumps(body).encode())
        req = urllib.request.Request(self.base + path, data=data, method="GET" if data is None else "POST")
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())

    def test_passes_undo_and_persistence(self):
        stroke = {"kind": "stroke", "pts": [[0, 0], [10, 10]], "color": "#000000", "size": 3, "opacity": 1, "brush": "round"}
        self.assertEqual(self.call("/api/pass", {"name": "a", "strokes": [stroke]})["n"], 1)
        self.call("/api/pass", {"name": "b", "strokes": [stroke, stroke]})
        self.assertEqual([p["name"] for p in self.call("/api/summary")["passes"]], ["a", "b"])
        self.assertEqual(self.call("/api/undo", {})["undone"]["name"], "b")
        saved = json.loads((self.tmp / "canvas.json").read_text())
        self.assertEqual([p["name"] for p in saved["passes"]], ["a"])

    def test_state_long_poll_returns_when_newer(self):
        v = self.call("/state")["version"]
        self.call("/api/status", {"request": "paint a boat"})
        st = self.call(f"/state?after={v}")
        self.assertGreater(st["version"], v)
        self.assertEqual(st["status"]["request"], "paint a boat")
        self.assertEqual(st["canvas"]["title"], "paint a boat")

    def test_new_canvas_keeps_history(self):
        stroke = {"kind": "dab", "pts": [[5, 5]], "color": "#000000", "size": 3, "opacity": 1, "brush": "round"}
        self.call("/api/pass", {"name": "a", "strokes": [stroke]})
        s = self.call("/api/new", {"width": 300, "height": 200, "ground": "naples-yellow"})
        self.assertEqual((s["canvas"]["width"], s["canvas"]["id"], s["passes"]), (300, 2, []))
        self.assertEqual(len(list((self.tmp / "history").iterdir())), 1)

    def test_tunnelled_requests_are_read_only(self):
        req = urllib.request.Request(self.base + "/api/new", data=b"{}", method="POST",
                                     headers={"X-Forwarded-For": "203.0.113.9"})
        with self.assertRaises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(e.exception.code, 403)
        req = urllib.request.Request(self.base + "/state", headers={"X-Forwarded-For": "203.0.113.9"})
        with urllib.request.urlopen(req, timeout=25) as r:
            self.assertFalse(json.loads(r.read())["local"])
        self.assertEqual(self.canvas.last_viewer, 0.0)

    def test_snapshot_round_trip(self):
        self.call("/state")  # a page is watching
        result = {}
        t = threading.Thread(target=lambda: result.update(self.call("/api/snapshot", {})))
        t.start()
        for _ in range(100):
            st = self.call("/state")
            if st["snap_req"]:
                break
        self.call(f"/snapshot.png?req={st['snap_req']}", raw=b"\x89PNG fake")
        t.join(5)
        self.assertEqual(result["path"], str(self.tmp / "canvas.png"))
        self.assertEqual((self.tmp / "canvas.png").read_bytes(), b"\x89PNG fake")


if __name__ == "__main__":
    unittest.main()

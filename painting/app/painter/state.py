"""The painting's state: the canvas, its passes of strokes, and the wall label.
Kept in out/canvas.json by the server, which is its only writer."""

import json
import time

from . import OUT
from .plan import color

DEFAULT = {"width": 600, "height": 450, "ground": "#efe9dc", "title": ""}


def fresh(width=None, height=None, ground=None, title="", canvas_id=1):
    return {
        "canvas": {
            "id": canvas_id,
            "width": width or DEFAULT["width"],
            "height": height or DEFAULT["height"],
            "ground": color(ground) if ground else DEFAULT["ground"],
            "title": title,
        },
        "passes": [],
        "status": {"request": "", "doing": "", "done": ""},
        "next_pass": 1,
        "version": 1,
        "snap_req": 0,
        "snap_done": 0,
    }


class State:
    def __init__(self, path=None):
        self.path = path or OUT / "canvas.json"
        try:
            self.data = json.loads(self.path.read_text())
        except (FileNotFoundError, ValueError):
            self.data = fresh()

    def save(self):
        self.data["version"] += 1
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data))
        tmp.replace(self.path)

    def new(self, width=None, height=None, ground=None, title=""):
        """Start a fresh canvas; the old one is kept in out/history/."""
        if self.data["passes"]:
            hist = self.path.parent / "history"
            hist.mkdir(parents=True, exist_ok=True)
            (hist / f"{time.strftime('%Y%m%d-%H%M%S')}.json").write_text(json.dumps(self.data))
        old = self.data
        self.data = fresh(width, height, ground, title, old["canvas"]["id"] + 1)
        self.data["version"] = old["version"]
        self.data["snap_req"], self.data["snap_done"] = old["snap_req"], old["snap_done"]
        self.save()

    def add_pass(self, name, strokes, say=""):
        n = self.data["next_pass"]
        self.data["next_pass"] += 1
        p = {"n": n, "name": name or f"pass {n}", "say": say, "strokes": strokes}
        self.data["passes"].append(p)
        self.save()
        return p

    def undo(self):
        if not self.data["passes"]:
            return None
        p = self.data["passes"].pop()
        self.save()
        return p

    def set_status(self, request=None, doing=None, done=None, end=False):
        s = self.data["status"]
        if request is not None:
            s.update(request=request, doing="", done="")
            if not self.data["canvas"]["title"] and not self.data["passes"]:
                self.data["canvas"]["title"] = request
        if doing is not None:
            s["doing"] = doing
        if done is not None:
            s.update(done=done, doing="")
        if end:
            s["doing"] = ""
        self.save()

    def summary(self):
        c = self.data["canvas"]
        return {
            "canvas": c,
            "passes": [{"n": p["n"], "name": p["name"], "strokes": len(p["strokes"]), "say": p["say"]}
                       for p in self.data["passes"]],
            "status": self.data["status"],
        }

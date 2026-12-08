"""The 3D view: MuJoCo plays the last motion path (`painter perform`) with a jointed arm
in a small studio, paints the canvas wherever the simulated brush touches it, and streams
what a camera sees.

    GET  /stream           MJPEG video of the studio
    GET  /status           {"playing": bool, "t": seconds, "total": seconds}
    POST /play?speed=N     play the canvas server's last motion path from the start
    POST /speed?speed=N    change the playback speed while it plays
    POST /stop
    GET  /camera, POST /camera?azimuth=&elevation=&distance=   the view, turned by dragging on the page

The controller is the simplest real one: every 10 ms it solves inverse kinematics for where
the brush tip should be 50 ms ahead, and position actuators drive the joints there under
physics (the arm's weight is compensated, as a real arm's controller would). Nothing collides:
the brush paints wherever its tip is within 1.5 mm of the canvas.
"""

import io
import json
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import mujoco
import numpy as np
from PIL import Image

CANVAS_SERVER = "http://canvas:8770"
FPS, WIDTH, HEIGHT = 20, 800, 600
VIEW = {"azimuth": 58.5, "elevation": -14.0, "distance": 1.9}   # degrees, m: from the front-left of the easel
CENTRE_Z = 1.2          # m: height of the canvas's centre
CONTROL_EVERY = 5       # physics steps (2 ms each) per control step
LEAD = 0.05             # s: the controller aims this far ahead on the path (measured best: about 1 mm of error)

STUDIO = """
<mujoco>
  <option timestep="0.002" gravity="0 0 -9.81"><flag contact="disable"/></option>
  <default><joint armature=".1" damping="5" limited="true"/></default>
  <visual><headlight ambient=".45 .45 .45" diffuse=".5 .5 .5"/><global offwidth="{w}" offheight="{h}"/></visual>
  <asset>
    <texture type="skybox" builtin="gradient" rgb1=".95 .94 .92" rgb2=".78 .77 .75" width="64" height="64"/>
    <texture name="floor" type="2d" builtin="checker" rgb1=".82 .8 .76" rgb2=".76 .74 .7" width="300" height="300"/>
    <material name="floor" texture="floor" texrepeat="6 6"/>
    <texture name="paint" type="2d" builtin="flat" rgb1="{ground}" width="{cw}" height="{ch}"/>
    <material name="paint" texture="paint"/>
  </asset>
  <worldbody>
    <light pos="1 -2 3" dir="-.3 .6 -1"/>
    <geom type="plane" size="3 3 .1" material="floor"/>
    <body name="easel" pos="0 0 {cz}">
      <geom type="box" size="{hx} .01 {hz}" pos="0 .01 0" material="paint"/>
      <geom type="capsule" fromto="-.2 .05 -{cz} -.12 .03 .3" size=".015" rgba=".45 .3 .18 1"/>
      <geom type="capsule" fromto=".2 .05 -{cz} .12 .03 .3" size=".015" rgba=".45 .3 .18 1"/>
      <geom type="capsule" fromto="0 .5 -{cz} 0 .05 .3" size=".015" rgba=".45 .3 .18 1"/>
      <geom type="box" size="{px} .012 {pz}" pos="{pcx} .012 {pcz}" rgba=".85 .76 .6 1"/>
      {wells}
    </body>
    <body name="base" pos=".3 -.6 0">
      <geom type="cylinder" size=".13 .03" pos="0 0 .03" rgba=".28 .29 .32 1"/>
      <body name="column" gravcomp="1">
        <joint name="yaw" type="hinge" axis="0 0 1" range="-90 90"/>
        <geom type="capsule" fromto="0 0 .03 0 0 .9" size=".05" rgba=".42 .43 .47 1"/>
        <body name="upper" pos="0 0 .9" gravcomp="1">
          <joint name="shoulder" type="hinge" axis="1 0 0" range="-80 100"/>
          <geom type="sphere" size=".065" rgba=".76 .38 .25 1"/>
          <geom type="capsule" fromto="0 0 0 0 .55 0" size=".04" rgba=".42 .43 .47 1"/>
          <body name="fore" pos="0 .55 0" gravcomp="1">
            <joint name="elbow" type="hinge" axis="1 0 0" range="-150 150"/>
            <geom type="sphere" size=".05" rgba=".76 .38 .25 1"/>
            <geom type="capsule" fromto="0 0 0 0 .5 0" size=".032" rgba=".42 .43 .47 1"/>
            <body name="hand" pos="0 .5 0" gravcomp="1">
              <joint name="wrist" type="hinge" axis="1 0 0" range="-110 110"/>
              <geom type="sphere" size=".035" rgba=".76 .38 .25 1"/>
              <geom type="capsule" fromto="0 .02 0 0 .17 0" size=".008" rgba=".54 .35 .2 1"/>
              <geom type="cylinder" fromto="0 .17 0 0 .19 0" size=".01" rgba=".73 .74 .76 1"/>
              <geom name="tuft" type="capsule" fromto="0 .19 0 0 .205 0" size=".009" rgba=".85 .78 .66 1"/>
              <site name="tip" pos="0 .215 0" size=".004"/>
            </body>
          </body>
        </body>
      </body>
    </body>
  </worldbody>
  <actuator>
    <position joint="yaw" kp="3000" kv="150"/>
    <position joint="shoulder" kp="3000" kv="150"/>
    <position joint="elbow" kp="2000" kv="100"/>
    <position joint="wrist" kp="600" kv="30"/>
  </actuator>
</mujoco>
"""


def hex_rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


class Studio:
    """One play: the model, the physics, the path and the canvas texture."""

    def __init__(self, path=None, canvas=None):
        canvas = canvas or {"width": 600, "height": 450, "ground": "#efe9dc"}
        self.cw, self.ch = int(canvas["width"]), int(canvas["height"])
        wells = (path or {}).get("palette") or []
        xs, ys = [w["x"] for w in wells] or [-85], [w["y"] for w in wells] or [15]
        xml = STUDIO.format(
            w=WIDTH, h=HEIGHT, cw=self.cw, ch=self.ch, cz=CENTRE_Z, hx=self.cw / 2000, hz=self.ch / 2000,
            ground=" ".join(f"{v / 255:.3f}" for v in hex_rgb(canvas["ground"])),
            px=(max(xs) - min(xs) + 40) / 2000, pz=(max(ys) - min(ys) + 50) / 2000,
            pcx=self.wx((max(xs) + min(xs)) / 2), pcz=self.wz((max(ys) + min(ys)) / 2 + 8) - CENTRE_Z,
            wells="\n".join(
                f'<geom type="cylinder" size=".008 .004" pos="{self.wx(w["x"]):.4f} -.002 {self.wz(w["y"]) - CENTRE_Z:.4f}" '
                f'zaxis="0 1 0" rgba="{" ".join(f"{v / 255:.3f}" for v in hex_rgb(w["color"]))} 1"/>' for w in wells))
        self.m = mujoco.MjModel.from_xml_string(xml)
        self.d = mujoco.MjData(self.m)
        self.ik_d = mujoco.MjData(self.m)
        self.tip = self.m.site("tip").id
        self.tuft = self.m.geom("tuft").id
        tex = self.m.texture("paint").id
        self.tex_id, adr = tex, self.m.tex_adr[tex]
        self.paint = self.m.tex_data[adr:adr + self.cw * self.ch * 3].reshape(self.ch, self.cw, 3)
        self.moves = (path or {}).get("moves") or []
        self.i, self.t, self.brush, self.dirty = 1, 0.0, None, True
        self.speed, self.playing = 1.0, False
        q = self.ik(self.target(0.0) if self.moves else np.array([0, -0.3, CENTRE_Z]), iters=200)
        self.d.qpos[:] = q
        self.d.ctrl[:] = q
        mujoco.mj_forward(self.m, self.d)

    # canvas mm to world m: the canvas face is the plane y = 0, its centre at (0, 0, CENTRE_Z)
    def wx(self, x):
        return (x - self.cw / 2) / 1000

    def wz(self, y):
        return CENTRE_Z - (y - self.ch / 2) / 1000

    def target(self, t):
        m = self.moves
        while self.i < len(m) - 1 and m[self.i]["t"] < t:
            if m[self.i].get("brush"):
                self.brush = m[self.i]["brush"]
                self.m.geom_rgba[self.tuft][:3] = np.array(hex_rgb(self.brush["color"])) / 255
            self.i += 1
        a, b = m[self.i - 1], m[self.i]
        f = 0.0 if b["t"] == a["t"] else min(1.0, max(0.0, (t - a["t"]) / (b["t"] - a["t"])))
        x, y, z = (a[k] + (b[k] - a[k]) * f for k in ("x", "y", "z"))
        return np.array([self.wx(x), -z / 1000, self.wz(y)])

    def ik(self, goal, iters=20):
        """Joint angles that put the brush tip at goal: damped least squares from the last answer."""
        d, jac = self.ik_d, np.zeros((3, self.m.nv))
        for _ in range(iters):
            mujoco.mj_kinematics(self.m, d)
            mujoco.mj_comPos(self.m, d)
            err = goal - d.site_xpos[self.tip]
            if np.linalg.norm(err) < 2e-4:
                break
            mujoco.mj_jacSite(self.m, d, jac, None, self.tip)
            d.qpos += jac.T @ np.linalg.solve(jac @ jac.T + 1e-4 * np.eye(3), err)
            np.clip(d.qpos, self.m.jnt_range[:, 0], self.m.jnt_range[:, 1], out=d.qpos)
        return d.qpos.copy()

    def lay_paint(self):
        """Paint the canvas texture where the simulated tip touches it (within 1.5 mm)."""
        x, y, z = self.d.site_xpos[self.tip]
        if not self.brush or y < -0.0015:
            return
        cx, cy = x * 1000 + self.cw / 2, (CENTRE_Z - z) * 1000 + self.ch / 2
        r = self.brush["size"] / 2
        x0, x1 = int(max(0, cx - r)), int(min(self.cw, cx + r + 1))
        y0, y1 = int(max(0, cy - r)), int(min(self.ch, cy + r + 1))
        if x0 >= x1 or y0 >= y1:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1]
        inside = ((xx - cx) ** 2 + (yy - cy) ** 2) <= r * r
        a = 0.35 * self.brush["opacity"]  # each touch adds a little paint, as a brush does
        block = self.paint[y0:y1, x0:x1].astype(float)
        block[inside] = block[inside] * (1 - a) + np.array(hex_rgb(self.brush["color"])) * a
        self.paint[y0:y1, x0:x1] = block.astype(np.uint8)
        self.dirty = True

    def advance(self, seconds):
        """Run the arm for this much of its own time."""
        steps = int(seconds / self.m.opt.timestep)
        for n in range(steps):
            if not self.moves or self.t >= self.moves[-1]["t"]:
                self.playing = False
                return
            if n % CONTROL_EVERY == 0:
                self.d.ctrl[:] = self.ik(self.target(self.t + LEAD))
                self.lay_paint()
            mujoco.mj_step(self.m, self.d)
            self.t += self.m.opt.timestep


class Show:
    """Runs the studio and keeps the latest JPEG frame."""

    def __init__(self):
        self.lock = threading.Lock()
        self.studio = Studio()
        self.cam = mujoco.MjvCamera()             # a free camera orbiting the easel
        self.cam.lookat[:] = (0, 0, CENTRE_Z - 0.05)
        self.set_view(**VIEW)

    def set_view(self, azimuth, elevation, distance):
        self.cam.azimuth = azimuth
        self.cam.elevation = max(-85.0, min(5.0, elevation))
        self.cam.distance = max(0.6, min(5.0, distance))
        self.studio.dirty = True
        self.frame, self.frame_id = b"", 0
        threading.Thread(target=self.loop, daemon=True).start()

    def play(self, speed):
        path = json.load(urllib.request.urlopen(CANVAS_SERVER + "/perform", timeout=30))
        canvas = json.load(urllib.request.urlopen(CANVAS_SERVER + "/api/summary", timeout=10))["canvas"]
        studio = Studio(path, canvas)
        studio.speed, studio.playing = speed, bool(studio.moves)
        with self.lock:
            self.studio = studio
            studio.dirty = True

    def loop(self):
        renderer = renderer_model = None
        while True:
            start = time.time()
            s = self.studio
            if renderer_model is s.m and not s.playing and not s.dirty and self.frame:
                time.sleep(1 / FPS)  # nothing has changed: keep the last frame
                continue
            with self.lock:
                if renderer is None or renderer_model is not s.m:
                    if renderer:
                        renderer.close()
                    renderer, renderer_model = mujoco.Renderer(s.m, HEIGHT, WIDTH), s.m
                    s.dirty = True
                if s.playing:
                    s.advance(s.speed / FPS)
                if s.dirty:
                    mujoco.mjr_uploadTexture(s.m, renderer._mjr_context, s.tex_id)
                    s.dirty = False
                renderer.update_scene(s.d, self.cam)
                pixels = renderer.render()
            buf = io.BytesIO()
            Image.fromarray(pixels).save(buf, "JPEG", quality=80)
            self.frame, self.frame_id = buf.getvalue(), self.frame_id + 1
            time.sleep(max(0.0, 1 / FPS - (time.time() - start)))


def make_handler(show):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send_json(self, code, body):
            data = json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            url = urlparse(self.path)
            if url.path == "/camera":
                c = show.cam
                return self.send_json(200, {"azimuth": c.azimuth, "elevation": c.elevation, "distance": c.distance})
            if url.path == "/status":
                s = show.studio
                return self.send_json(200, {"playing": s.playing, "t": round(s.t, 1),
                                            "total": s.moves[-1]["t"] if s.moves else 0})
            if url.path == "/stream":
                self.send_response(200)
                self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                seen, sent = -1, 0.0
                try:
                    while True:
                        # a new frame, or the same one again every half second: a browser shows a
                        # frame of this stream only when the next one arrives
                        if show.frame and (show.frame_id != seen or time.time() - sent > 0.5):
                            seen, frame, sent = show.frame_id, show.frame, time.time()
                            self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: "
                                             + str(len(frame)).encode() + b"\r\n\r\n" + frame + b"\r\n")
                        time.sleep(1 / (2 * FPS))
                except (BrokenPipeError, ConnectionResetError):
                    return
            self.send_json(404, {"error": "not found"})

        def do_POST(self):
            url = urlparse(self.path)
            if url.path == "/play":
                speed = float(parse_qs(url.query).get("speed", ["20"])[0])
                try:
                    show.play(speed)
                except Exception as e:  # the canvas server has no path yet, or is not up
                    return self.send_json(409, {"error": f"no motion path to play: {e}"})
                return self.send_json(200, {"playing": show.studio.playing})
            if url.path == "/camera":
                q = {k: float(v[0]) for k, v in parse_qs(url.query).items()}
                c = show.cam
                show.set_view(q.get("azimuth", c.azimuth), q.get("elevation", c.elevation), q.get("distance", c.distance))
                return self.send_json(200, {"azimuth": c.azimuth, "elevation": c.elevation, "distance": c.distance})
            if url.path == "/speed":
                show.studio.speed = float(parse_qs(url.query).get("speed", ["20"])[0])
                return self.send_json(200, {"speed": show.studio.speed})
            if url.path == "/stop":
                show.studio.playing = False
                show.studio.dirty = True  # one more frame, as it stopped
                return self.send_json(200, {"playing": False})
            self.send_json(404, {"error": "not found"})

        def do_OPTIONS(self):
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST")
            self.end_headers()

    return Handler


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8771), make_handler(Show()))
    server.daemon_threads = True
    server.serve_forever()

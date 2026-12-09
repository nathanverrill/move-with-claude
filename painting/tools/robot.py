"""The Franka Panda (MuJoCo Menagerie) paints a PAL painting in a studio, under MuJoCo physics, recorded
for Rerun's viewer. It plans the brush's motion (plan.py), follows it, and says how it went.

    docker compose run --rm painting python tools/robot.py <in.pal.json or sketch.svg> <studio.json> <out.rrd> \\
        [--until SECONDS] [--room <room.xml>] [--seed 1]

A pass with `freedom` is realized first (realize.py), with the same seed as paint.py uses. Its choices:
- The Panda stands where the studio says (`robot`: base and facing), holding a 20 cm brush in its
  hand; the brush tip is a site at its end. With --room (a room's MuJoCo model from the
  environment, environment/capture/), it stands in that room, which is shown but not collided
  with; without one, on a pedestal on a floor.
- The arm starts from Menagerie's home pose, or from READY (folded back, clear of a board close in
  front) if home can't reach the first target: the solver is drawn toward its start pose all along.
- Every 10 ms, mink solves inverse kinematics for the brush tip's target (position, and the brush
  pointing into the surface it works on; its roll about its own axis is left free, because holding
  it drove the last joint into its limit on long strokes). The Panda's own position actuators then
  drive the joints there under MuJoCo physics, with gravity compensation and velocity feedforward
  (each joint is commanded at q + (kv/kp) * dq/dt, cancelling the actuators' damping lag), as a real
  arm's controller does. Measured on the squirrel: without them the tip trailed its target by
  15.7 mm (median, while touching); with them, 0.6 mm.
- Before each stroke and each dip, the toolpath's clock waits until the tip is within SETTLE_MM of
  where the segment starts (at most MAX_SETTLE s), so the arm arrives settled after a fast move. The
  execution result records the arm's own times, so the waiting shows.
- The bristles are a spring: a tuft on a slide joint along the brush, touching the canvas and
  palette under contact physics (nothing else collides), so "touching" is real contact. The arm
  presses about PRESS_MM past the toolpath's surface; like a hand, not exactly the same every time:
  within ±PRESS_FREEDOM of it, more likely near it, drifting smoothly from each stroke's start to its
  end (seeded, so a run can be repeated). The bristles' limit (BEND_MM, then the ferrule) is never
  loosened. The spring is SPRING times stiffer than a real brush (K_REAL) and the friction SPRING times
  lower (MU_REAL): the same bend and drag as a real brush, with a push large enough to sense (a real
  brush's is too small for the simulation to hold steady). Force is reported divided by SPRING, as the
  real brush would feel it.
- A stroke's error is measured along the surface; one over ERROR_LIMIT_MM is a tracking failure. A
  target the solver misses by more than UNREACHABLE_MM while painting or dipping is unreachable.
"""

import argparse
import json
import math
import os
from pathlib import Path

import mink
import mujoco
import numpy as np
import rerun as rr
import rerun.blueprint as rrb

from plan import plan
from realize import realize
from sketch import load

PANDA = Path(os.environ["MENAGERIE"]) / "franka_emika_panda" / "panda.xml"
ROBOT = f"Franka Emika Panda (MuJoCo Menagerie {os.environ['MENAGERIE_COMMIT'][:7]}), mink IK, MuJoCo {mujoco.__version__}"
CONTROL_DT, PHYSICS_PER_CONTROL = 0.01, 5                       # s; MuJoCo's 2 ms steps per control step
IK_ITERS = 3
READY = [0, -0.5, 0, -2.5, 0, 2.0, 0.785]                       # folded back: clear of a board close in front
ORIENTATION_COST = [0.3, 0.3, 0.0]                              # the brush's roll about its own axis is free
SETTLE_MM, MAX_SETTLE = 2.0, 1.0
ERROR_LIMIT_MM, UNREACHABLE_MM = 5.0, 10.0
K_REAL, MU_REAL = 100.0, 0.5            # N/m (about 0.5 N at 5 mm of bend) and bristle-on-canvas friction: estimates
SPRING = 20                             # how much stiffer the simulated bristles are than real (and less slippery)
PRESS_MM, BEND_MM, TUFT_KG = 2.0, 10.0, 0.02   # press past touch; the most the bristles bend (then the ferrule); tuft mass
PRESS_FREEDOM = 0.1                             # a hand's variation in pressing, as a share of PRESS_MM
LOG_EVERY = 10                                                  # control steps between logged robot poses (10 Hz)


def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def to_ws(pose, x, y, z):
    """A point in a surface frame (mm) in the workspace (m)."""
    return (np.array(pose["origin"]) + x * np.array(pose["x_axis"]) + y * np.array(pose["y_axis"])
            + z * np.array(pose["normal"])) / 1000


def from_ws(pose, p):
    """A workspace point (m) in a surface frame (mm)."""
    d = np.asarray(p) * 1000 - np.array(pose["origin"])
    return np.array([d @ pose["x_axis"], d @ pose["y_axis"], d @ pose["normal"]])


def pointing_into(pose):
    """The brush's rotation when it points into a surface: its z along -normal, its x along the surface's x."""
    z, x = -np.array(pose["normal"], float), np.array(pose["x_axis"], float)
    return np.column_stack([x, np.cross(z, x), z])


# --- the scene ---------------------------------------------------------------------------------

def add_board(world, pose, width, height, rgba):
    """A thin board whose front face is a surface of the studio."""
    x, y, n = (np.array(pose[k], float) for k in ("x_axis", "y_axis", "normal"))
    quat = np.zeros(4)
    mujoco.mju_mat2Quat(quat, np.column_stack([x, y, np.cross(x, y)]).flatten())
    world.add_geom(type=mujoco.mjtGeom.mjGEOM_BOX, pos=to_ws(pose, width / 2, height / 2, 0) - n * 0.01,
                   quat=quat, size=[width / 2000, height / 2000, 0.01], rgba=rgba,
                   contype=0, conaffinity=1, friction=[MU_REAL / SPRING, 0.005, 0.0001])


def build_scene(toolpath, pal, room=None):
    """The Panda with a brush where the studio puts it, the canvas, palette and wells, and the room (or
    a pedestal and floor). Returns the compiled model and the scene's MJCF file (for Rerun)."""
    studio, canvas = toolpath["studio"], pal["canvas"]
    spec = mujoco.MjSpec.from_file(str(PANDA))
    if room:                                         # the scanned room, by absolute paths so the scene file finds it
        room_spec = mujoco.MjSpec.from_file(room)
        for asset in [*room_spec.meshes, *room_spec.textures]:
            if asset.file:
                asset.file = str((Path(room).parent / room_spec.meshdir / asset.file).resolve())
        spec.worldbody.add_frame().attach_body(room_spec.worldbody.first_body(), "room/", "")
    for g in spec.geoms:                             # only the bristles and the boards collide
        g.contype = g.conaffinity = 0
    spec.keys[0].qpos = [*spec.keys[0].qpos, 0.0]    # the bristles' slide joint, at rest
    for body in spec.bodies:                         # gravity compensation, as a real arm's controller has
        if body.name != "world":
            body.gravcomp = 1
    robot = studio["robot"]
    base, yaw = spec.body("link0"), math.radians(robot["facing"])
    base.pos, base.quat = np.array(robot["base"]) / 1000, [math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)]
    brush = spec.body("hand").add_body(name="brush")
    for kind, z0, z1, radius, colour in ((mujoco.mjtGeom.mjGEOM_CAPSULE, 0.06, 0.17, 0.006, [.54, .35, .2, 1]),     # handle
                                         (mujoco.mjtGeom.mjGEOM_CYLINDER, 0.17, 0.185, 0.008, [.75, .76, .78, 1])):  # ferrule
        brush.add_geom(type=kind, fromto=[0, 0, z0, 0, 0, z1], size=[radius, 0, 0], rgba=colour)
    brush.add_site(name="brush_tip", pos=[0, 0, 0.2])   # where the bristle tip is at rest: the arm's target
    tuft, k = brush.add_body(name="bristles", pos=[0, 0, 0.185]), K_REAL * SPRING
    tuft.add_geom(name="tuft", type=mujoco.mjtGeom.mjGEOM_CAPSULE, fromto=[0, 0, 0, 0, 0, 0.008], size=[0.007, 0, 0],
                  rgba=[.85, .78, .66, 1], contype=1, conaffinity=0, friction=[MU_REAL / SPRING, 0.005, 0.0001], mass=TUFT_KG)
    tuft.add_joint(name="bend", type=mujoco.mjtJoint.mjJNT_SLIDE, axis=[0, 0, -1], range=[0, BEND_MM / 1000],
                   limited=mujoco.mjtLimited.mjLIMITED_TRUE, stiffness=[k, 0, 0], damping=[2 * np.sqrt(k * TUFT_KG), 0, 0])
    tuft.add_site(name="bristle_tip", pos=[0, 0, 0.015])

    world, (mx, my, mz) = spec.worldbody, base.pos
    if not room:                                     # a pedestal and a floor
        world.add_geom(type=mujoco.mjtGeom.mjGEOM_BOX, pos=[mx, my, mz / 2], size=[0.12, 0.12, mz / 2], rgba=[.3, .31, .34, 1],
                       contype=0, conaffinity=0)
        world.add_geom(type=mujoco.mjtGeom.mjGEOM_BOX, pos=[0, -0.3, -0.005], size=[1.2, 1.2, 0.005], rgba=[.82, .8, .76, 1],
                       contype=0, conaffinity=0)
    add_board(world, studio["canvas"], canvas["width"], canvas["height"], [*np.array(rgb(canvas["ground"])) / 255, 1])
    palette = studio["palette"]
    add_board(world, palette, palette["width"], palette["height"], [.85, .76, .6, 1])
    for paint, (wx, wy) in toolpath["wells"].items():
        world.add_geom(type=mujoco.mjtGeom.mjGEOM_CYLINDER, pos=to_ws(palette, wx, wy, 1), size=[0.008, 0.001, 0],
                       rgba=[*np.array(rgb(pal["paints"][paint]["color"])) / 255, 1])
    scene = PANDA.parent / "painting_scene.xml"     # beside panda.xml, so its mesh paths resolve
    scene.write_text(spec.to_xml())
    return spec.compile(), scene


# --- following the toolpath --------------------------------------------------------------------

class Timeline:
    """The toolpath as one timeline: at time t, the segment, the target (in its frame and in the
    workspace) and the brush's rotation (pointing into the surface the segment works on, or for
    travel, the one it is going to)."""

    def __init__(self, toolpath):
        self.studio, self.segments, self.i = toolpath["studio"], toolpath["segments"], 0
        self.end = self.segments[-1]["points"][-1][0]

    def surface(self, i):
        return next((self.studio[s["frame"]] for s in self.segments[i:] if s["frame"] != "workspace"), self.studio["canvas"])

    def at(self, t):
        while self.i < len(self.segments) - 1 and self.segments[self.i]["points"][-1][0] < t:
            self.i += 1
        seg = self.segments[self.i]
        pts = seg["points"]
        k = next((k for k in range(1, len(pts)) if pts[k][0] >= t), len(pts) - 1)
        a, b = np.array(pts[k - 1]), np.array(pts[k])
        local = a[1:] + (b[1:] - a[1:]) * (0.0 if b[0] == a[0] else float(np.clip((t - a[0]) / (b[0] - a[0]), 0, 1)))
        ws = local / 1000 if seg["frame"] == "workspace" else to_ws(self.studio[seg["frame"]], *local)
        return seg, self.i, local, ws, pointing_into(self.surface(self.i))


class Controller:
    """mink inverse kinematics for the brush tip, turned into actuator commands with velocity feedforward."""

    def __init__(self, model, qpos):
        self.config = mink.Configuration(model, qpos)
        self.tip = mink.FrameTask("brush_tip", "site", position_cost=1.0, orientation_cost=ORIENTATION_COST, lm_damping=1.0)
        self.posture = mink.PostureTask(model, cost=1e-3)
        self.posture.set_target_from_configuration(self.config)
        self.limits = [mink.ConfigurationLimit(model)]
        self.lag = -model.actuator_biasprm[:7, 2] / model.actuator_gainprm[:7, 0]   # kv/kp of each joint's actuator

    def solve(self, ws, rot, iters=IK_ITERS):
        """Move the solution toward the tip at ws. Returns the actuator commands and the residual (mm)."""
        self.tip.set_target(mink.SE3.from_rotation_and_translation(mink.SO3.from_matrix(rot), ws))
        q0 = self.config.q.copy()
        for _ in range(iters):
            vel = mink.solve_ik(self.config, [self.tip, self.posture], CONTROL_DT, "daqp", damping=1e-3, limits=self.limits)
            self.config.integrate_inplace(vel, CONTROL_DT)
        qdot = (self.config.q - q0) / CONTROL_DT
        residual = np.linalg.norm(self.config.get_transform_frame_to_world("brush_tip", "site").translation() - ws) * 1000
        return self.config.q[:7] + self.lag * qdot[:7], residual


def close(cur, strokes, dips, failures):
    """At the end of a segment: its stroke or dip entry for the execution result, and any failures."""
    seg = cur["seg"]
    if seg["kind"] == "paint":
        err = cur["err"] or [0.0]
        entry = {"stroke": seg["stroke"], "touched": [round(cur["touch"][0], 3), round(cur["touch"][-1], 3)] if cur["touch"] else None,
                 "contact_fraction": round(min(1.0, cur["touching"] / cur["planned"]), 3) if cur["planned"] else 0.0,
                 "error_mm": {"mean": round(float(np.mean(err)), 2), "max": round(float(np.max(err)), 2)},
                 "path": cur["path"][::5]}
        strokes.append(entry)
        if not cur["touch"]:
            failures.append({"t": cur["t0"], "kind": "no_contact", "stroke": seg["stroke"], "detail": "the brush never touched"})
        elif entry["error_mm"]["max"] > ERROR_LIMIT_MM:
            failures.append({"t": cur["t0"], "kind": "tracking", "stroke": seg["stroke"], "detail": f"max error {entry['error_mm']['max']} mm"})
    elif seg["kind"] == "dip":
        reached = bool(cur["min_z"] <= 0)
        dips.append({"paint": seg["paint"], "t": cur["t0"], "reached": reached})
        if not reached:
            failures.append({"t": cur["t0"], "kind": "missed_dip", "detail": f"{seg['paint']}: {cur['min_z']:.1f} mm short"})


def follow(toolpath, model, until):
    """Run the arm along the toolpath. Returns the execution result's parts, the logged joint motion and
    the bristles' bend and force while touching."""
    data = mujoco.MjData(model)
    mujoco.mj_resetDataKeyframe(model, data, 0)
    timeline = Timeline(toolpath)
    tip_id, bristle_id, tuft_id = model.site("brush_tip").id, model.site("bristle_tip").id, model.geom("tuft").id
    bend_adr, force6 = model.jnt_qposadr[model.joint("bend").id], np.zeros(6)
    pressing = []                                    # (bend mm, force N as a real brush feels it), while touching
    canvas, palette = toolpath["studio"]["canvas"], toolpath["studio"]["palette"]

    _, _, _, ws, rot = timeline.at(0.0)              # start at rest at the first target: from home, or READY if
    for start in (data.qpos[:7].copy(), READY):      # home can't reach it (the arm is drawn toward its start pose)
        q = data.qpos.copy()
        q[:7] = start
        control = Controller(model, q)
        data.ctrl[:7], residual = control.solve(ws, rot, iters=300)
        if residual < UNREACHABLE_MM:
            break
    data.qpos[:] = control.config.q
    mujoco.mj_forward(model, data)

    rng, press = np.random.default_rng(0), {}

    def pressed(ws, seg, idx, tt):
        """The target pressed past the surface: about PRESS_MM, drifting from the stroke's start to its end."""
        if idx not in press:                         # this stroke's pressure at its start and at its end
            press[idx] = np.clip(rng.normal(0, PRESS_FREEDOM / 2, 2), -PRESS_FREEDOM, PRESS_FREEDOM)
        t0, t1 = seg["points"][0][0], seg["points"][-1][0]
        k = 0.0 if t1 == t0 else min(1.0, max(0.0, (tt - t0) / (t1 - t0)))
        mm = PRESS_MM * (1 + press[idx][0] + (press[idx][1] - press[idx][0]) * k)
        return ws - np.array(timeline.surface(idx)["normal"]) * mm / 1000

    strokes, dips, failures, motion = [], [], [], []
    cur, holding, held = None, False, 0.0
    t, tt, step = 0.0, 0.0, 0                       # t: the arm's time; tt: the toolpath's time
    end = min(timeline.end, until or timeline.end)
    while tt <= end:
        seg, idx, local, ws, rot = timeline.at(tt)
        if seg["kind"] != "travel":                  # press past the surface the toolpath touches
            ws = pressed(ws, seg, idx, tt)
        if cur is None or cur["idx"] != idx:
            if cur:
                close(cur, strokes, dips, failures)
            cur = {"idx": idx, "seg": seg, "t0": round(t, 3), "touch": [], "planned": 0, "touching": 0, "err": [],
                   "path": [], "min_z": 1e9, "unreachable": False}
            if seg["kind"] != "travel":              # hold at the start of a stroke or dip until the arm settles
                tt, holding, held = seg["points"][0][0], True, 0.0
                seg, idx, local, ws, rot = timeline.at(tt)
                ws = pressed(ws, seg, idx, tt)

        data.ctrl[:7], residual = control.solve(ws, rot)
        for _ in range(PHYSICS_PER_CONTROL):
            mujoco.mj_step(model, data)
        achieved, tip, force = data.site_xpos[tip_id].copy(), data.site_xpos[bristle_id].copy(), 0.0
        for c in range(data.ncon):                   # the push of the bristles on the canvas or palette
            if tuft_id in (data.contact[c].geom1, data.contact[c].geom2):
                mujoco.mj_contactForce(model, data, c, force6)
                force += force6[0]
        contact = force > 0

        if residual > UNREACHABLE_MM and seg["kind"] != "travel" and not cur["unreachable"]:   # in travel it only trails the swing
            cur["unreachable"] = True
            failures.append({"t": round(t, 3), "kind": "unreachable", "detail": f"IK residual {residual:.1f} mm",
                             **({"stroke": seg["stroke"]} if seg["kind"] == "paint" else {})})
        if seg["kind"] == "paint":
            here = from_ws(canvas, tip)
            if local[2] == 0:                        # the plan says the brush touches here
                cur["planned"] += 1
                cur["err"].append(float(np.linalg.norm((here - local)[:2])))
            if contact:
                pressing.append((data.qpos[bend_adr] * 1000, force / SPRING))
                cur["touching"] += 1
                cur["touch"].append(t)
                cur["path"].append([round(t, 3), *(round(float(v), 2) for v in here)])
        elif seg["kind"] == "dip":
            cur["min_z"] = min(cur["min_z"], 0.0 if contact else from_ws(palette, tip)[2])
        if step % LOG_EVERY == 0:
            motion.append((t, data.qpos.copy()))

        if holding and np.linalg.norm(achieved - ws) * 1000 > SETTLE_MM and held < MAX_SETTLE:
            held += CONTROL_DT
        else:
            holding, tt = False, tt + CONTROL_DT
        t, step = t + CONTROL_DT, step + 1
    if cur:
        close(cur, strokes, dips, failures)
    return strokes, dips, failures, motion, {"arm_seconds": round(t, 2), "toolpath_seconds": round(min(tt, end), 2),
                                             "complete": end >= timeline.end}, pressing


# --- recording and results ---------------------------------------------------------------------

def record(out_rrd, scene, model, motion, strokes, toolpath, pal):
    """A Rerun recording: the robot from its MJCF scene, its joints over arm_time, and each painted mark."""
    rr.init("move-with-claude-painting")
    rr.save(out_rrd)
    rr.send_blueprint(rrb.Blueprint(rrb.Spatial3DView(origin="/", name="Studio", contents=[
        "+ /**", "- /**/collision_geometries/**"], time_ranges=[rrb.VisibleTimeRange(
        "arm_time", start=rrb.TimeRangeBoundary.infinite(), end=rrb.TimeRangeBoundary.cursor_relative())])))  # marks stay visible
    tree = rr.mjcf.MjcfTree.from_file_path(scene)
    tree.log_to_recording()
    times = [t for t, _ in motion]
    for joint in tree.joints():
        if joint.joint_type in ("hinge", "slide"):
            adr = model.jnt_qposadr[model.joint(joint.name).id]
            rr.send_columns(f"transforms/{joint.name}", indexes=[rr.TimeColumn("arm_time", duration=times)],
                            columns=joint.compute_transform_columns([float(q[adr]) for _, q in motion], clamp=False))
    canvas = toolpath["studio"]["canvas"]
    brush_paint = {s["stroke"]: (s["brush"], s["paint"]) for s in toolpath["segments"] if s["kind"] == "paint"}
    for s in strokes:                                # one entity, each mark at the time the brush lifted
        if s["path"]:
            brush, paint = brush_paint[s["stroke"]]
            rr.set_time("arm_time", duration=s["touched"][1])
            pts = [to_ws(canvas, x, y, 0) - np.array(canvas["normal"]) * 0.0005 for _, x, y, _ in s["path"]]
            rr.log("painted", rr.LineStrips3D([pts], radii=pal["brushes"][brush]["size"] / 2000,
                                               colors=[rgb(pal["paints"][paint]["color"])]))


def summarize(strokes, dips, failures, timing):
    touched = [s for s in strokes if s["touched"]]
    return {**timing, "strokes": len(strokes), "strokes_touched": len(touched),
            "contact_fraction_mean": round(float(np.mean([s["contact_fraction"] for s in strokes])), 3) if strokes else 0,
            "error_mm_mean": round(float(np.mean([s["error_mm"]["mean"] for s in touched])), 2) if touched else 0,
            "error_mm_max": round(max((s["error_mm"]["max"] for s in strokes), default=0), 2),
            "dips": len(dips), "dips_reached": sum(d["reached"] for d in dips), "failures": len(failures)}


def run(toolpath, pal, until, out_rrd, room=None):
    """Follow the toolpath, record it for Rerun, and return how it went."""
    model, scene = build_scene(toolpath, pal, room)
    strokes, dips, failures, motion, timing, pressing = follow(toolpath, model, until)
    if pressing:
        bend, f = np.array(pressing).T
        print(f"While touching: bend median {np.median(bend):.2f} mm (95% under {np.percentile(bend, 95):.2f}); "
              f"force as a real brush feels it median {np.median(f):.3f} N (95% under {np.percentile(f, 95):.3f}, max {f.max():.2f})")
    record(out_rrd, scene, model, motion, strokes, toolpath, pal)
    return {"robot": ROBOT, "strokes": strokes, "dips": dips, "failures": failures,
            "summary": summarize(strokes, dips, failures, timing)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pal")
    ap.add_argument("studio")
    ap.add_argument("rrd")
    ap.add_argument("--until", type=float, help="stop after this many seconds of painting")
    ap.add_argument("--room", help="a room's MuJoCo model (from environment/capture/) to paint in")
    ap.add_argument("--seed", type=int, default=1, help="realizes each pass's freedom; paint.py uses the same")
    a = ap.parse_args()
    doc = realize(load(a.pal, a.seed), a.seed)
    result = run(plan(doc, json.load(open(a.studio))), doc, a.until, a.rrd, a.room)
    s = result["summary"]
    print(f"{s['arm_seconds']} s of arm time ({'complete' if s['complete'] else 'partial'}): "
          f"{s['strokes_touched']}/{s['strokes']} strokes touched, contact {s['contact_fraction_mean']:.0%}, "
          f"error mean {s['error_mm_mean']} mm, max {s['error_mm_max']} mm; "
          f"dips {s['dips_reached']}/{s['dips']}; {s['failures']} failures. {a.rrd}")

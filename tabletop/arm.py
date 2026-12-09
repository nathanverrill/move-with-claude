"""A Franka Panda at a table of blocks, in MuJoCo, one command at a time.

  python arm.py reset tasks/<task>.json [--seed N]   a new scene from a task; the seed nudges the blocks
  python arm.py observe [--image]                    blocks, gripper and objective as JSON; --image also
                                                     writes out/view.png (front and top views)
  python arm.py move X Y Z [--yaw DEG]               the gripper (between the fingertips) to X Y Z metres,
                                                     fingers pointing down, turned DEG about the vertical
  python arm.py grasp | release                      close or open the fingers
  python arm.py evaluate                             the task's success checks

The world lives on between commands in out/state.npz. MuJoCo does the physics: blocks are pushed, slide,
topple and fall; the arm moves through Menagerie's own joint position actuators, with mink solving the
inverse kinematics. Nothing about any task is built in: these are the arm's only skills.
"""
import argparse
import fcntl
import json
import os
from pathlib import Path

import mink
import mujoco
import numpy as np

HERE = Path(__file__).parent
STATE = HERE / "out" / "state.npz"
PANDA = Path(os.environ.get("MENAGERIE", HERE / ".menagerie")) / "franka_emika_panda" / "panda.xml"   # from setup.sh
HOME = [0, 0, 0, -1.57079, 0, 1.57079, -0.7853]
OPEN, CLOSED = 255, 0
SPEED = 0.25           # m/s, along a straight line
DT = 0.01              # control period, s


def arm_spec():
    spec = mujoco.MjSpec.from_file(str(PANDA))
    spec.body("hand").add_site(name="tcp", pos=[0, 0, 0.1034])   # between the fingertips
    for body in spec.bodies:
        body.gravcomp = 1                                            # as the real Panda's controller does
    for key in list(spec.keys):
        spec.delete(key)
    return spec


def build(task, seed):
    spec = arm_spec()
    world = spec.worldbody
    spec.add_texture(name="grid", type=mujoco.mjtTexture.mjTEXTURE_2D, builtin=mujoco.mjtBuiltin.mjBUILTIN_CHECKER,
                     width=64, height=64, rgb1=[0.84, 0.82, 0.76], rgb2=[0.74, 0.72, 0.66])
    floor = spec.add_material(name="grid", texrepeat=[40, 40])        # 5 cm squares, corners on multiples of 5 cm
    floor.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = "grid"
    world.add_geom(type=mujoco.mjtGeom.mjGEOM_PLANE, size=[2, 2, 0.05], material="grid")
    world.add_light(pos=[0.5, 0, 2], dir=[0, 0, -1], diffuse=[0.45, 0.45, 0.45])
    rng = np.random.default_rng(seed)
    for name, o in task["objects"].items():
        half = np.array(o["size"]) / 2
        jitter = rng.uniform(-0.02, 0.02, 2) if seed else np.zeros(2)
        yaw = rng.uniform(-0.4, 0.4) if seed else 0.0
        body = world.add_body(name=name, pos=[*(np.array(o["pos"]) + jitter), half[2]],
                              quat=[np.cos(yaw / 2), 0, 0, np.sin(yaw / 2)])
        body.add_freejoint()
        body.add_geom(type=mujoco.mjtGeom.mjGEOM_BOX, size=half, rgba=o["rgba"], density=600,
                      friction=[1.0, 0.01, 0.001])
    return spec.compile()


class World:
    def __init__(self, task_file, seed, state=None, touched=(), disturbed=False):
        self.task_file, self.seed = task_file, seed
        self.task = json.loads((HERE / task_file).read_text())
        self.model = build(self.task, seed)
        self.data = mujoco.MjData(self.model)
        self.names = list(self.task["objects"])
        self.touched = set(touched)
        self.disturbed = disturbed          # the task's disturbance, if it has one, happens once
        if state is None:
            self.data.qpos[:7], self.data.qpos[7:9] = HOME, 0.04
            self.data.ctrl[:7], self.data.ctrl[7] = HOME, OPEN
        else:
            mujoco.mj_setState(self.model, self.data, state, mujoco.mjtState.mjSTATE_INTEGRATION)
        mujoco.mj_forward(self.model, self.data)
        self.arm_root = self.model.body("link0").id
        self.fingers = {self.model.body("left_finger").id, self.model.body("right_finger").id}

    @classmethod
    def load(cls):
        s = np.load(STATE, allow_pickle=False)
        return cls(str(s["task"]), int(s["seed"]), s["state"], [str(t) for t in s["touched"]], bool(s["disturbed"]))

    def save(self):
        STATE.parent.mkdir(exist_ok=True)
        size = mujoco.mj_stateSize(self.model, mujoco.mjtState.mjSTATE_INTEGRATION)
        state = np.empty(size)
        mujoco.mj_getState(self.model, self.data, state, mujoco.mjtState.mjSTATE_INTEGRATION)
        np.savez(STATE, task=self.task_file, seed=self.seed, state=state, touched=sorted(self.touched),
                 disturbed=self.disturbed)

    # --- what the world looks like ---------------------------------------------------------------------

    def contacts(self):
        """(object, whether by a finger) for each contact between the arm and an object."""
        for c in self.data.contact[: self.data.ncon]:
            for a, b in ((c.geom1, c.geom2), (c.geom2, c.geom1)):
                obj, other = self.model.geom_bodyid[a], self.model.geom_bodyid[b]
                name = self.model.body(obj).name
                if name in self.names and self.model.body_rootid[other] == self.arm_root:
                    yield name, other in self.fingers

    def holding(self):
        """The object both fingers touch, if any."""
        found = {}
        for c in self.data.contact[: self.data.ncon]:
            for a, b in ((c.geom1, c.geom2), (c.geom2, c.geom1)):
                if self.model.geom_bodyid[b] in self.fingers:
                    found.setdefault(self.model.body(self.model.geom_bodyid[a]).name, set()).add(self.model.geom_bodyid[b])
        both = [n for n in self.names if len(found.get(n, ())) == 2]
        return both[0] if both else None

    def obj(self, name):
        body = self.data.body(name)
        z = body.xmat.reshape(3, 3)
        size = self.task["objects"][name]["size"]
        corners = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]) * np.array(size) / 2
        tops = (corners @ z.T)[:, 2] + body.xpos[2]
        return {"center": rnd(body.xpos), "size": size, "yaw_deg": round(float(np.degrees(np.arctan2(z[1, 0], z[0, 0]))), 1),
                "upright": bool(z[2, 2] > np.cos(np.radians(15))), "top_z": round(float(tops.max()), 3),
                "bottom_z": round(float(tops.min()), 3)}

    def gripper(self):
        site = self.data.site("tcp")
        x = site.xmat.reshape(3, 3)[:, 0]
        return {"pos": rnd(site.xpos), "yaw_deg": round(float(np.degrees(np.arctan2(x[1], x[0]))), 1),
                "opening_mm": round(float(self.data.qpos[7] + self.data.qpos[8]) * 1000, 1),
                "holding": self.holding()}

    def observe(self):
        out = {"objective": self.task["objective"], "time_s": round(self.data.time, 2), "gripper": self.gripper()}
        if self.task.get("sense") == "camera":           # no poses: only what the cameras show
            out["objects"] = {n: {"size": self.task["objects"][n]["size"]} for n in self.names}
        else:
            out["objects"] = {n: self.obj(n) for n in self.names}
        return out

    def image(self, path):
        from PIL import Image
        views = []
        with mujoco.Renderer(self.model, 480, 640) as r:
            for azimuth, elevation in ((180, -25), (180, -89)):
                cam = mujoco.MjvCamera()
                cam.lookat[:], cam.distance, cam.azimuth, cam.elevation = (0.45, 0, 0.1), 1.3, azimuth, elevation
                r.update_scene(self.data, cam)
                views.append(r.render())
        Image.fromarray(np.hstack(views)).save(path)

    # --- what the arm does -----------------------------------------------------------------------------

    def run(self, seconds):
        steps = max(1, round(DT / self.model.opt.timestep))
        for _ in range(round(seconds / DT)):
            mujoco.mj_step(self.model, self.data, steps)
            for name, finger in self.contacts():
                if not finger:
                    self.touched.add(name)

    def move(self, target, yaw_deg=None):
        before = {n: self.data.body(n).xpos.copy() for n in self.names}
        held = self.holding()
        ik = arm_ik(self.data.qpos[:9])
        start = mink.SE3.from_matrix(np.block([[self.data.site("tcp").xmat.reshape(3, 3), self.data.site("tcp").xpos[:, None]],
                                                [np.zeros((1, 3)), 1]]))
        now = self.gripper()["yaw_deg"]
        yaw = now if yaw_deg is None else now + (yaw_deg - now + 90) % 180 - 90   # the fingers are symmetric
        end = mink.SE3.from_rotation_and_translation(down(np.radians(yaw)), np.array(target, float))
        delta = (start.inverse() @ end).log()
        duration = max(np.linalg.norm(end.translation() - start.translation()) / SPEED, 0.4)
        n = round(duration / DT)
        slip = self.slip_step(held, end.translation() - start.translation(), n)
        for i in range(n + 60):                                          # the line, then 0.6 s to settle
            if i == slip:
                self.data.ctrl[7], self.disturbed = OPEN, True          # the grip fails for a moment
            if slip >= 0 and i == slip + 25:
                self.data.ctrl[7] = CLOSED
            s = min(1.0, (i + 1) / n)
            ik.goal.set_target(start @ mink.SE3.exp(delta * (3 * s * s - 2 * s ** 3)))
            self.data.ctrl[:7] = ik.solve()
            self.run(DT)
        error = np.linalg.norm(self.data.site("tcp").xpos - target)
        still = self.holding()
        moved = {k: round(float(np.linalg.norm(self.data.body(k).xpos - p)) * 1000) for k, p in before.items()
                 if k != still and np.linalg.norm(self.data.body(k).xpos - p) > 0.005}
        return {"reached": bool(error < 0.005), "error_mm": round(float(error) * 1000, 1), "gripper": self.gripper(),
                "objects_moved_mm": moved, "arm_has_touched": sorted(self.touched)}

    def slip_step(self, held, travel, n):
        """When the task's disturbance makes a held object slip: part way along the first long carry."""
        d = self.task.get("disturbance", {})
        if held and "slip_at" in d and not self.disturbed and np.linalg.norm(travel[:2]) > 0.1:
            return round(d["slip_at"] * n)
        return -1

    def fingers_to(self, ctrl):
        self.data.ctrl[7] = ctrl
        self.run(0.8)
        return {"gripper": self.gripper()}


class arm_ik:
    """mink inverse kinematics on the arm alone, for the gripper's pose, kept close to the home posture."""

    def __init__(self, q):
        spec = arm_spec()
        self.model = spec.compile()
        self.config = mink.Configuration(self.model, np.array(q))
        self.goal = mink.FrameTask("tcp", "site", position_cost=1.0, orientation_cost=0.5, lm_damping=1.0)
        self.posture = mink.PostureTask(self.model, cost=1e-3)
        self.posture.set_target(np.array([*HOME, 0.04, 0.04]))
        self.limits = [mink.ConfigurationLimit(self.model)]

    def solve(self):
        for _ in range(5):
            v = mink.solve_ik(self.config, [self.goal, self.posture], DT, "daqp", damping=1e-3, limits=self.limits)
            self.config.integrate_inplace(v, DT)
        return self.config.q[:7]


def down(yaw):
    """Fingers pointing down; the gripper's x axis at yaw; the fingers close along its y axis."""
    x = np.array([np.cos(yaw), np.sin(yaw), 0.0])
    z = np.array([0.0, 0.0, -1.0])
    return mink.SO3.from_matrix(np.column_stack([x, np.cross(z, x), z]))


def evaluate(w):
    results = []
    for check, *names in w.task["success"]:
        if check == "on":
            a, b = w.obj(names[0]), w.obj(names[1])
            ax, bx = np.array(a["center"][:2]), np.array(b["center"][:2])
            ok = (np.linalg.norm(ax - bx) < min(b["size"][:2]) / 2 and abs(a["bottom_z"] - b["top_z"]) < 0.01
                  and w.holding() != names[0])
        elif check == "upright":
            ok = w.obj(names[0])["upright"]
        elif check == "untouched":
            ok = names[0] not in w.touched
        results.append({"check": [check, *names], "passed": bool(ok)})
    return {"objective": w.task["objective"], "success": all(r["passed"] for r in results), "checks": results}


def rnd(v):
    return [round(float(x), 3) for x in v]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("reset"); r.add_argument("task"); r.add_argument("--seed", type=int, default=0)
    o = sub.add_parser("observe"); o.add_argument("--image", action="store_true")
    m = sub.add_parser("move"); m.add_argument("xyz", type=float, nargs=3); m.add_argument("--yaw", type=float)
    sub.add_parser("grasp"); sub.add_parser("release"); sub.add_parser("evaluate")
    a = p.parse_args()
    STATE.parent.mkdir(exist_ok=True)
    lock = open(STATE.parent / "state.lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX)                       # one command at a time on the shared world

    if a.cmd == "reset":
        w = World(a.task, a.seed)
        w.run(0.5)                                         # let the blocks settle
        out = w.observe()
    else:
        w = World.load()
        if a.cmd == "observe":
            out = w.observe()
            if a.image or w.task.get("sense") == "camera":
                w.image(HERE / "out" / "view.png")
                out["image"] = ("out/view.png (left: from in front, looking back at the robot, +y to the right; "
                                "right: from above, robot base at the top, +x down the picture, +y to the right; "
                                "the floor's squares are 5 cm, their corners on multiples of 5 cm)")
        elif a.cmd == "move":
            out = w.move(a.xyz, a.yaw)
        elif a.cmd == "grasp":
            out = w.fingers_to(CLOSED)
        elif a.cmd == "release":
            out = w.fingers_to(OPEN)
        else:
            out = evaluate(w)
    w.save()
    print(json.dumps(out))


if __name__ == "__main__":
    main()

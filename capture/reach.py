"""Can the robot reach a painting surface, and what does it hit? With mink (inverse kinematics
on MuJoCo) for a Franka Panda attached as panda/ in a scene that has a box site "surface".

    python reach.py scenes/whiteboard-panda.xml   # -> out/reach/whiteboard-panda.xml, view it with
    python capture.py out/reach/whiteboard-panda.xml --view

For a grid of points on the surface, the brush tip (a point BRUSH beyond the fingertips; the brush
is not modelled as a shape) is aimed straight into it, starting from each pose in the scene's keyframes:
- without the room's collisions: can the arm reach it at all?
- if that pose hits the room, with mink's collision avoidance: is there a way around?
Each point is out of reach (red), blocked by the room (orange) or reached (green). Each reached
pose is then held for 2 s under physics, to see how far the brush tip strays and whether the arm
touches the room. The overlay model has the markers and a keyframe for each reached pose.
"""

import sys
from pathlib import Path

import mink
import mujoco
import numpy as np

TCP, BRUSH = 0.1034, 0.10    # m: hand to fingertips (Franka's flange-to-TCP), and the brush beyond them
# (CoACD makes a scanned surface about 2 cm thicker than it is: the fingers need more than that to spare)
GRID = 7                     # points across and up the surface
POS_TOL, ROT_TOL = 0.005, 0.05   # m, rad
GRIPPER_OPEN = 255           # the Panda's gripper actuator, fully open


def nums(a):
    return " ".join(f"{x:.4f}" for x in a)


def solve(cfg, tasks, limits, target, steps=400, dt=0.01):
    """Start from each of the model's poses in turn (IK can settle in a local minimum from one)."""
    for start in range(cfg.model.nkey):
        cfg.update_from_keyframe(cfg.model.key(start).name)
        tasks[1].set_target_from_configuration(cfg)
        tasks[0].set_target(target)
        for _ in range(steps):
            cfg.integrate_inplace(mink.solve_ik(cfg, tasks, dt, "daqp", damping=1e-3, limits=limits), dt)
            err = tasks[0].compute_error(cfg)
            if np.linalg.norm(err[:3]) < POS_TOL and np.linalg.norm(err[3:]) < ROT_TOL:
                return True
    return False


def main(scene):
    spec = mujoco.MjSpec.from_file(scene)
    spec.body("panda/hand").add_site(name="tcp", pos=[0, 0, TCP + BRUSH])
    m = spec.compile()
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    centre = d.site("surface").xpos.copy()
    axes = d.site("surface").xmat.reshape(3, 3).copy()
    sx, sy, _ = m.site("surface").size

    def collision_geoms(prefix):
        return [g for g in range(m.ngeom) if m.body(m.geom_bodyid[g]).name.startswith(prefix)
                and (m.geom_contype[g] or m.geom_conaffinity[g])]
    base = ("panda/link0", "panda/link1")  # stand on the desk: not counted as hitting it
    arm = [g for g in collision_geoms("panda/") if m.body(m.geom_bodyid[g]).name not in base]
    room = collision_geoms("room/")

    cfg = mink.Configuration(m)
    tasks = [mink.FrameTask("tcp", "site", position_cost=1.0, orientation_cost=0.5),
             mink.PostureTask(m, cost=1e-2)]
    free = [mink.ConfigurationLimit(m)]
    guarded = free + [mink.CollisionAvoidanceLimit(m, [(arm, room)], minimum_distance_from_collisions=0.005,
                                                   collision_detection_distance=0.1)]
    aim = np.column_stack([axes[:, 0], -axes[:, 1], -axes[:, 2]])  # the brush points into the surface

    def hits(q):
        """What the arm touches in the room at q: the link, its height and its distance out from the surface."""
        d.qpos[:] = q
        mujoco.mj_forward(m, d)
        return sorted({(m.body(m.geom_bodyid[c.geom1 if c.geom1 in arm else c.geom2]).name,
                        round(c.pos[2], 2), round((c.pos - centre) @ axes[:, 2], 2))
                       for c in d.contact[:d.ncon] if c.dist < 0 and {c.geom1, c.geom2} & set(arm)
                       and {c.geom1, c.geom2} & set(room)})

    results, blocked = [], []
    for v in np.linspace(sy - 0.03, -sy + 0.03, GRID):
        for u in np.linspace(-sx + 0.03, sx - 0.03, GRID):
            p = centre + axes @ [u, v, 0]
            target = mink.SE3.from_rotation_and_translation(mink.SO3.from_matrix(aim), p)
            if not solve(cfg, tasks, free, target):
                results.append((p, "out of reach", None))
                continue
            q_free = cfg.q.copy()
            if not hits(q_free):
                results.append((p, "reached", q_free))
            elif solve(cfg, tasks, guarded, target):  # it hit something: find a way around it
                results.append((p, "reached", cfg.q.copy()))
            else:
                results.append((p, "blocked", None))
                blocked.append((u, v, hits(q_free)[:1]))

    print(f"{GRID} x {GRID} points on the surface, brush aimed straight in:")
    for kind in ("reached", "blocked", "out of reach"):
        print(f"  {kind:<13} {sum(r[1] == kind for r in results)}")
    print("Rows top to bottom, R reached, B blocked by the room, . out of reach:")
    for row in range(GRID):
        print("  " + " ".join({"reached": "R", "blocked": "B", "out of reach": "."}[r[1]]
                              for r in results[row * GRID:(row + 1) * GRID]))
    print("Blocked: what the arm would hit reaching it (u, v: m across and up from the surface's centre):")
    for u, v, h in blocked:
        print(f"  {u:+.2f} {v:+.2f}  " + "; ".join(f"{link} at {z:.2f} m up, {o:+.2f} m out from the surface"
                                                  for link, z, o in h))

    drift, touching = [], 0
    for p, _, q in results:  # under physics: does the arm's controller hold each reached pose?
        if q is None:
            continue
        mujoco.mj_resetData(m, d)
        d.qpos[:], d.ctrl[:] = q, [*q[:7], GRIPPER_OPEN]
        for _ in range(int(2 / m.opt.timestep)):
            mujoco.mj_step(m, d)
        drift.append(np.linalg.norm(d.site("tcp").xpos - p))
        touching += bool(hits(d.qpos.copy()))
    if drift:
        print(f"Held for 2 s under physics: the brush tip strays {np.median(drift) * 1000:.0f} mm "
              f"(at most {max(drift) * 1000:.0f} mm); touching the room after: {touching} of {len(drift)}.")

    colours = {"reached": ".2 .8 .3 1", "blocked": "1 .55 .1 1", "out of reach": ".9 .15 .15 1"}
    out = Path("out/reach") / Path(scene).name
    out.parent.mkdir(parents=True, exist_ok=True)
    sites = "\n".join(f'    <site pos="{nums(p)}" size=".012" rgba="{colours[k]}"/>' for p, k, _ in results)
    keys = "\n".join(f'    <key name="reach{i}" qpos="{nums(q)}" ctrl="{nums([*q[:7], GRIPPER_OPEN])}"/>'
                     for i, (_, _, q) in enumerate(results) if q is not None)  # ctrl: the actuators hold the pose
    out.write_text(f'<mujoco>\n  <include file="{Path(scene).resolve()}"/>\n'
                   f'  <worldbody>\n{sites}\n  </worldbody>\n  <keyframe>\n{keys}\n  </keyframe>\n</mujoco>\n')
    print(f"Markers and reached poses: {out}")


if __name__ == "__main__":
    main(sys.argv[1])

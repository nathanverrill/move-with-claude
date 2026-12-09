# Painting v2: architecture

v1 (tag `v1-poc`) proved the loop: Claude writes a painting as stroke plans, something paints them, Claude looks at the result and corrects it. v2 keeps that loop and rebuilds the rest from established open-source tools, as independent stages joined by **contracts**: files with a published schema that any tool can produce or consume.

The aim is not a robot that reproduces a painting exactly, nor one that adds fake imperfections. It is a robot that paints the way a painter makes decisions:
- **Precision in execution.** The physics (bristles, contact, force limits) is modelled well enough to be believable, not to the last decimal.
- **Freedom in expression.** A stroke is an intention with room around it (somewhere around here, a little heavier), not an exact point. How much room is the painter's choice: tight for a highlight in an eye, loose for foliage.
- **Feedback in creation.** When an intention is complete, the painter takes stock of what actually came out, and keeps, builds on or corrects it before the next one.

## Stages and contracts

```
painter ──► PAL ──► realize ──► PAL ──┬──► preview ──► PNG ──► take stock      (Claude looks at it)
(intention,      (one painting        │
 freedom)         of it)              └──► planner ──► toolpath ──► robot adapter ──┬──► execution result
                                              ▲                                     └──► Rerun recording ──► viewer
                                           studio
```

| Stage | Reads | Writes | Built on | Where |
|---|---|---|---|---|
| **Painter** (the input) | a request | PAL | Claude, painter agents and skills, seeded scripts such as the squirrel's `generate.py` | `.claude/`, `baseline/`, `paintings/` |
| **PAL tools** | PAL | advice; v1 plans → PAL | Python's standard library | `tools/pal/` |
| **Realize** | PAL with `freedom` | PAL: one painting of that intention | Python's standard library | `tools/realize/` |
| **Preview** | PAL | PNG | libmypaint (MyPaint's brush engine) and its brush collection, from Debian; pycairo | `tools/preview/` |
| **Take stock** | a PNG | what fresh reviewers saw, each in one view | Pillow; Claude Code (`claude -p`), one fresh call per view | `tools/take-stock/` |
| **Planner** | PAL, studio | toolpath | Python's standard library | `tools/planner/` |
| **Robot adapter: Franka Panda** | toolpath, PAL (for colours) | execution result, Rerun recording | MuJoCo 4.1.0, the Menagerie Panda (`526cc49`), mink 1.4.0, rerun-sdk 0.45.0 | `tools/robot-panda/` |
| **Viewer** | Rerun recording | a view in the browser | Rerun's web viewer | the `viewer` service |
| **Schema check** | any contract | ok, or the errors | check-jsonschema 0.40.0 | `tools/schema-check/` |

Each stage is a small command-line tool that reads files and writes the next, run as a `docker compose` service (`compose.yaml`); take stock runs on the host, because it calls Claude Code. Upstream versions are pinned. No stage knows how another is implemented; the custom code is glue.

## The contracts

| Contract | Spec | Schema | Says |
|---|---|---|---|
| **PAL** | `contracts/pal/PAL.md` | `pal.schema.json` | The intended painting. |
| **Studio** | `contracts/toolpath/TOOLPATH.md` | `contracts/studio/studio-1.schema.json` | Where the canvas and palette are. |
| **Toolpath** | `contracts/toolpath/TOOLPATH.md` | `toolpath-1.schema.json` | Where the brush tip goes, and when. |
| **Execution result** | `contracts/execution/EXECUTION.md` | `execution-1.schema.json` | What a robot actually did. |

All are checked with `check-jsonschema`. Checks a schema cannot express, such as whether a stroke's paint exists, belong to the stage that reads the file.

### PAL: the Painting Action Language

Ours, and still being shaped, so it has no version yet. It describes **the intended painting** in a painter's terms, not robot motion: no robots, joints, simulators or timing, so the same painting works on any embodiment.
- **Frame:** millimetres; the origin is the top-left corner of the painted surface, x right, y down.
- **Content:** the canvas (size, ground colour), paints (colour, optional pigment recipe), brushes (shape, bristle, size), and passes of strokes.
- **A pass is one intention:** its `name` says what it sets out to do, `check` what completing it means, and `freedom` how freely its strokes may land (tight, some or loose).
- **A stroke** follows a path, a dab touches a point, a fill covers an area. Each has a paint, a brush, an opacity, a technique (normal, dry, glaze), and how the brush is handled: pressure (light, medium, heavy), start (touch or press) and end (lift or taper).
- **IDs:** every stroke's ID travels through the toolpath and the execution result, so a problem can be traced to the stroke that caused it.

### Studio, toolpath and execution result

These carry a version in their files (`"toolpath": "1.0"`): a new optional field is a minor version, anything else a new major version.
- The **studio** gives the canvas and palette poses in a workspace frame (mm, z up), each surface's axes and normal written out.
- The **toolpath** is the brush tip's path over time for one studio, independent of any robot: **paint** segments in the canvas frame (with the PAL stroke ID), **dip** segments in the palette frame, **travel** in the workspace frame. How it is planned (lift, speeds, touch-down, fill rows, wells) is documented in `tools/planner/plan.py`.
- The **execution result**, written by a robot adapter, simulated or real: per stroke, when the brush touched, the share of planned contact and the error; per dip, whether it reached the paint; failures by kind (`unreachable`, `tracking`, `no_contact`, `missed_dip`). It lets Claude tell an **artistic** problem (the plan is wrong) from an **execution** problem (the robot did not do what was planned).

## The painting process

The monet agent paints the way the skills describe, one intention at a time:

1. **Write an intention** as one pass of PAL: its brushes and how each stroke is handled (`brushwork`), its paints (`paint-and-palette`), its `check` and `freedom`.
2. **Check how it is described:** `tools/pal/too_exact.py` says where it is written more like a machine than a hand (no freedom, one handling or brush size throughout, ruled or gridded marks).
3. **Realize and preview it:** `realize` places each stroke within its freedom; the preview paints it with real brushes.
4. **Take stock when the intention is complete** (`take-stock`): fresh reviewers each see the whole painting one way (as it is, tilted, blurred, mirrored, small) and one asks whether it looks like AI slop. Taking stock looks only at the image, always between strokes. The reviewers don't know the intent; the painter does, and keeps, builds on, corrects, or sets notes aside.

`tools/take-stock/when.py` finds the same pauses in a finished painting: the end of every pass, and any pass the robot got wrong.

**Why pause at completed intentions.** Earlier versions of `when.py` chose pauses by numbers (a weighted score, then rules). Tested on the squirrel against pauses at fixed intervals and at random, with a judge saying which issues found at a pause were still there at the end: looks inside the block-in were mostly wasted (0 to 56% of their issues lasted, against usually 60 to 85% later); the rule-based version's looks were 82% lasting, against 71% for fixed intervals and 70% at random. The useful pauses were the ends of passes. (The experiment and its full results are in git history, up to commit `b9cff96`.)

**What taking stock found.** On the finished squirrel, the reviewers agreed on the flat, pasted-on squirrel and the mechanical dashes on the trunk; the blurred view alone found that the shoreline and trunk cut the picture into stiff, equal blocks. After "trunk and limbs" (10 strokes, at stroke 1,506 of 4,560) it already found the structural problems still there at the end.

## The brush on the robot

The robot's bristles are a spring touching the canvas and palette under contact physics, so touching is real contact. A real brush pushes back with a fraction of a newton, too little for the simulation to hold steady: at real stiffness the bristles bounce, keeping contact 18% of the time. So the spring is 20 times stiffer than a real brush and its friction 20 times lower: the same bend and drag, with a push large enough to sense. On the squirrel's first 24 strokes it keeps contact 99% of the time at 0.17 N as a real brush would feel it; at 50 times the arm itself starts to yield. The arm presses about 2 mm past the surface, within ±10%, drifting smoothly through each stroke, as a hand does.

The planner brings the brush down fast to 5 mm above the surface, then at 20 mm/s. Plunging at 400 mm/s had peaked at 4.1 N and doubled the error; landing gently brought the peak to 0.3 N and the mean error to 1.3 mm.

## Regression baseline

`baseline/squirrel/` is the v1 squirrel, unchanged: its generator and six plans, v1's render, the same painting as PAL, and v2's preview. Every stage is tested on it; generated files (toolpaths, execution results, recordings) are rebuilt from it rather than committed. Comparing v2's preview with v1's render is a sanity check that the painting came through intact, not a score: v1's render is not the truth.

## Steps

| Step | Status | Proves |
|---|---|---|
| 0. Skeleton, baseline, rules | Done | The baseline's generator writes the same plans without v1 code. |
| 1. PAL | Done | The squirrel fully in PAL: 4,560 strokes matching v1's canvas state exactly. |
| 2. Preview: PAL → PNG | Done | Claude can look again, at real brush marks (MyPaint). |
| 3. Planner: PAL + studio → toolpath | Done | Every stroke in PAL order; continuous across canvas, palette and workspace frames to 0.05 mm. |
| 4. Robot adapter: Franka Panda, in Rerun | In progress | The toolpath on a physics-simulated Panda with a sprung brush. The first 2 minutes: every stroke touched, every dip reached, 1.3 mm mean error. |
| 5. Swap the robot: UR5e | | No change to PAL, the planner or the painter. |
| 6. The loop and beyond | | Claude's paint, look and correct loop over these stages; a real studio from `environment/capture/`; a humanoid; a real robot through ROS 2. |

## Known issues

- **Long runs drift.** At the whiteboard it shows within two minutes: after a clean first minute, the error grows to a 9.5 mm mean (2.3 mm from the ready pose). Over the whole squirrel (85 minutes of arm time), the Panda degrades after a clean start: 3,846 of 4,583 strokes touched, 44 of 66 dips reached, a mean error of 37 mm (measured before the sprung brush). The likely cause is the warm-started solver settling into poor arm poses over many dips; not yet diagnosed.
- **The web viewer is heavy.** Rerun's browser viewer struggles with a recording of the whole painting (92 MB); two minutes (10 MB) loads.
- **The preview has no canvas texture,** so a dry stroke cannot skip over the grain as real dry brush does, and a flat soft brush and a filbert paint alike.
- **The planner doesn't use the brush's handling yet:** it paints every stroke at one speed and depth, whatever its pressure, start and end.

## Where it happens: the environment

Painting is the first task of one project; `environment/` is where it happens. `environment/capture/` turns an iPhone scan into a MuJoCo model of the room and tests the Panda's reach in it, with the same robot and pinned tools. The **studio** file is the hand-off: `find_surface.py` finds the canvas in a scan, and `studio.py` writes the room's scene out as a studio, with where the robot stands (studio 1.1). The planner plans for it, and the robot adapter paints standing there, inside the room's MuJoCo model (`--room`). The baseline keeps the hand-written `contracts/studio/easel.studio.json`. The parts share contracts and pinned tools, never code; the environment folder is mounted read-only into the planner and robot adapter, to read its studios and rooms.

The robot starts from Menagerie's home pose, or from a folded "ready" pose if home can't reach the first target (with the room loaded, home misses it by 19 cm, for a reason not yet found). At the whiteboard, the two start poses paint the same for the first minute (0.7 mm error) and then diverge: 2.3 mm mean error over two minutes from ready, 9.5 mm from home. That is the long-run drift (see the known issues), nudged by where the arm starts, not a cure.

## Ports

| Port | Used by |
|---|---|
| 9090, 9876 | painting: Rerun's web viewer and its data server |
| 9091 | painting: the viewer and a recording on one port (`share`, Caddy), for one ngrok tunnel |
| 8772 | environment (capture): MuJoCo Studio |

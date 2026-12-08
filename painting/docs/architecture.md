# Painting v2: architecture

v1 (tag `v1-poc`) proved the loop: Claude writes a painting as stroke plans, something paints them, Claude looks at the result and corrects it. v2 keeps that loop and its engineering, and rebuilds the rest from established open-source tools as independent stages joined by **contracts**: files with a published, versioned schema that any tool can produce or consume.

## Stages and contracts

```
generators ──► PAL ──┬──► preview ──► PNG                       (Claude looks at it)
 (input)             │
                     └──► planner ──► toolpath ──► robot adapter ──► execution result
                                         ▲               │
                               studio ───┘               └──► viewer (Rerun)
```

| Stage | Reads | Writes | Built on |
|---|---|---|---|
| **Generators** (the input) | a request | PAL | Claude, painter agents and skills, scripts such as the squirrel's `generate.py` |
| **Preview** | PAL | PNG | an open-source 2D renderer (step 2) |
| **Planner** | PAL, studio | toolpath | open-source path tools where they fit (step 4) |
| **Robot adapter** | toolpath, studio | execution result, robot log | MuJoCo, MuJoCo Menagerie (Franka Panda first), mink (step 5) |
| **Viewer** | PAL, toolpath, execution result | (a view) | Rerun (step 3) |

Each stage is a small command-line tool that reads contract files and writes the next one. Stages are containerized where that helps, pinning upstream versions so upgrading is a version bump. No stage knows how another is implemented.

## The contracts

### 1. PAL: Painting Action Language (artistic intent)

`contracts/pal/` holds the spec and its JSON Schema. PAL describes **the intended painting**, not robot motion. It has no robots, joints, simulators, timing or palette positions, so the same artwork works on any embodiment.

- **Units:** millimetres.
- **Canvas frame:** the origin is the top-left corner of the painted surface, x points right, y points down, and the plane of the surface is z = 0.
- **Content:** the canvas (size, ground colour), paints (colour, plus an optional pigment recipe), brushes (shape, size), and passes. A pass is a list of strokes: a stroke along a path, a dab at a point, or a fill of an area, each with a paint, a brush, an opacity and a technique.
- **IDs:** every pass and stroke has an ID (for example `p3.120`). The toolpath and the execution result carry these IDs, so any problem can be traced back to the stroke that caused it.

### 2. Toolpath (motion intent)

The brush tip's path over time for one studio layout, independent of any robot. It says where the brush tip is, when it touches, lifts or travels, and when it dips in which paint, each step tagged with the PAL stroke it serves. Its frames are explicit:

- **`canvas`:** the PAL canvas frame, plus z, the height above the surface toward the painter, in mm.
- **`palette`:** origin at the palette's top-left, the same axes; each paint's well has a position in this frame.
- **`workspace`:** the studio's world frame, in mm, with z up. The **studio** file (configuration, not art) gives the poses of the canvas and palette frames in the workspace, so a planner or an adapter can transform between frames rather than assume they coincide.

### 3. Execution result (what actually happened)

Written by a robot adapter, simulated or real: the achieved brush-tip positions over time, contact events (touch and lift, with the stroke ID), dips, and failures (unreachable target, tracking error over a limit, lost contact), all timestamped. This lets Claude tell an **artistic** problem (the plan is wrong) from an **execution** problem (the robot did not do what was planned).

### Versioning and validation

Each contract has a schema version in its files (`"pal": "1.0"`). A breaking change bumps the major version, and consumers refuse majors they do not know. Schemas are JSON Schema (2020-12), checked with the existing `check-jsonschema` tool rather than custom code. Checks a schema cannot express, such as whether a stroke's paint ID exists, belong to the stage that reads the file.

## Regression baseline

`baseline/squirrel/` is the v1 squirrel, unchanged:
- its generator (`generate.py`) and the six stroke plans it writes;
- the v1 render (`v1-render.png`).

Every step is checked against it. The first v2 milestone is the same squirrel painted through PAL and the preview renderer. No new painting or robot behaviour comes until that works.

## Steps

| Step | Proves |
|---|---|
| 0. Skeleton: this document, the baseline, the rules | The baseline is self-contained: its generator writes the same plans without v1 code. |
| 1. PAL: spec, schema, validation, v1 plans → PAL | The squirrel is fully described by PAL (6 passes, 4,560 strokes), and the schema accepts it. |
| 2. Preview: PAL → PNG | The squirrel rendered from PAL alone; compared with `v1-render.png`; Claude can look again. |
| 3. Planner: PAL + studio → toolpath | Every PAL stroke painted in order; the path continuous across the canvas, palette and workspace frames; dips at each paint's own well. |
| 4. Robot adapter: Franka Panda, shown in Rerun | The same toolpath on the Panda (MuJoCo, Menagerie, mink), with an execution result, played back on Rerun's timeline (play, speed, scrub) in the browser. |
| 5. Swap the robot: UR5e | No change to PAL, the planner or the generators. |
| 6. The loop and beyond | Claude's paint, look and correct loop over these stages; sharing; the Unitree G1 humanoid; a real robot through ROS 2. |

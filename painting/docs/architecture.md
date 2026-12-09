# Painting v2: architecture

v1 (tag `v1-poc`) proved the loop: Claude writes a painting as stroke plans, something paints them, Claude looks at the result and corrects it. v2 keeps that loop and its engineering, and rebuilds the rest from established open-source tools as independent stages joined by **contracts**: files with a published, versioned schema that any tool can produce or consume.

The aim is not a robot that reproduces a painting exactly, nor one that adds fake imperfections. It is a robot that paints the way a painter makes decisions:
- **Precision in execution.** The physics (bristles, contact, force limits) is modelled and kept, well enough to be believable, not to the last decimal.
- **Freedom in expression.** A stroke is an intention with room around it (somewhere around here, a little heavier), not an exact point. How much room is the painter's choice: tight for a highlight in an eye, loose for foliage.
- **Feedback in creation.** When an intention is complete, the painter takes stock of what actually came out, and keeps, builds on or corrects it before the next intention.

## Stages and contracts

```
generators ──► PAL ──► realize ──► PAL ──┬──► preview ──► PNG ──► take stock    (Claude looks at it)
 (input)    (intention,        (one       │
             freedom)          painting)  └──► planner ──► toolpath ──► robot adapter ──┬──► execution result
                                                 ▲                                     └──► Rerun recording ──► viewer
                                              studio
```

| Stage | Reads | Writes | Built on | Where |
|---|---|---|---|---|
| **Generators** (the input) | a request | PAL | Claude, painter agents and skills, seeded scripts such as the squirrel's `generate.py` | `.claude/`, `baseline/` |
| **Realize** | PAL with `freedom` | PAL: one painting of that intention | Python's standard library | `tools/realize/` |
| **Preview** | PAL | PNG | libmypaint (MyPaint's brush engine) and the mypaint-brushes collection, from Debian; pycairo for the PNG | `tools/preview/` |
| **Planner** | PAL, studio | toolpath | Python's standard library | `tools/planner/` |
| **Robot adapter: Franka Panda** | toolpath (with its studio), PAL (for colours) | execution result, Rerun recording | MuJoCo 4.1.0, the Panda from MuJoCo Menagerie (commit `526cc49`), mink 1.4.0, rerun-sdk 0.45.0 | `tools/robot-panda/` |
| **Take stock** | a PNG of the painting (and a PAL, to find its completed intentions) | what fresh reviewers saw in each view; where to pause | Pillow; Claude Code (`claude -p`), one fresh call per view | `tools/take-stock/` |
| **Viewer** | Rerun recording | (a view in the browser) | Rerun's web viewer | the `viewer` service |
| **Schema check** | any contract | ok, or the errors | check-jsonschema 0.40.0 | `tools/schema-check/` |

Each stage is a small command-line tool that reads contract files and writes the next one, run as a `docker compose` service (`compose.yaml`). Upstream versions are pinned, so upgrading is a version bump. No stage knows how another is implemented. The custom code is glue only: about 100 lines per stage.

## The contracts

| Contract | Spec | Schema | Says |
|---|---|---|---|
| **PAL** | `contracts/pal/PAL.md` | `pal.schema.json` | The intended painting: canvas, paints, brushes, passes of strokes. |
| **Studio** | `contracts/toolpath/TOOLPATH.md` | `contracts/studio/studio-1.schema.json` | Where the canvas and palette are. Configuration, not art. |
| **Toolpath** | `contracts/toolpath/TOOLPATH.md` | `toolpath-1.schema.json` | Where the brush tip goes, and when. |
| **Execution result** | `contracts/execution/EXECUTION.md` | `execution-1.schema.json` | What a robot actually did. |

### PAL: the Painting Action Language (artistic intent)

PAL describes **the intended painting**, not robot motion. It has no robots, joints, simulators, timing or palette positions, so the same artwork works on any embodiment.

- **Units:** millimetres.
- **Canvas frame:** the origin is the top-left corner of the painted surface, x points right, y points down, and the surface is z = 0.
- **Content:** the canvas (size, ground colour), paints (colour, plus an optional pigment recipe), brushes (shape, size), and passes of strokes. A stroke follows a path, a dab touches a point (with an optional angle), and a fill covers an area. Each has a paint, a brush, an opacity and a technique. Opacity is the coverage the finished mark should achieve, not a property of the paint.
- **IDs:** every pass and stroke has an ID (for example `p3.120`). The toolpath and the execution result carry them, so a problem can be traced to the stroke that caused it.

### Studio and toolpath (motion intent)

The **studio** gives the canvas and palette poses in a workspace frame (mm, z up): each surface's origin, x and y axes, and its normal toward the painter, written out rather than computed, because a y-down canvas frame has the opposite handedness from the workspace.

The **toolpath** is the brush tip's path over time for one studio, independent of any robot. Its segments are in explicit frames:
- **paint**, in the canvas frame, with the PAL stroke ID;
- **dip**, in the palette frame, at the paint's well;
- **travel**, in the workspace frame.

Every PAL stroke is painted in PAL's order. How it is planned (lift, speeds, fill rows, wells) is the planner's choice, documented in `tools/planner/plan.py`.

### Execution result (what actually happened)

Written by a robot adapter, simulated or real:
- per stroke: when the brush touched, the share of planned contact it achieved, and its error against the plan;
- per dip: whether the brush reached the paint;
- failures, each timestamped, by kind: `unreachable`, `tracking`, `no_contact`, `missed_dip`.

This lets Claude tell an **artistic** problem (the plan is wrong) from an **execution** problem (the robot did not do what was planned). The adapter's choices (what counts as touching, error limits, its controller) are documented in `tools/robot-panda/run.py`.

### Versions and validation

PAL is still being shaped, so it has no version yet: its fields change as the painting needs them. The studio, toolpath and execution result carry their version in their files (`"toolpath": "1.0"`): a new optional field is a minor version, anything else a new major version with a new schema file, and readers refuse majors they do not know. All four are checked with `check-jsonschema`. Checks a schema cannot express, such as whether a stroke's paint exists, belong to the stage that reads the file.

## Taking stock: changing how the painting is seen

A painter steps back, squints, tilts their head or checks a mirror: the painting stays the same and
the way of seeing changes, which breaks the habit of seeing what was meant. `tools/take-stock/` does
the same:
- `take_stock.py` takes the current painting (a PNG) in. For every way of looking listed in the
  `take-stock` skill (now: fresh, tilted, blurred, mirrored and small), all at once, it transforms the
  whole painting (`views.py`, in memory) and asks a separate Claude call about that one view. Each
  call gets one image and a two-line prompt: no brief, no history, no tools and no project files.
- Each reviewer's notes are mapped back onto the painting and grouped by place. A note seen only in
  a changed view is a discovery.
- `when.py` says when to look: **when an intention is complete.**
  - In PAL a pass is one intention ("trunk and limbs", "foliage in sun").
  - The painter can say in words what completing each one means (`check`).
  - A pass the robot got wrong is a pause too.
  - Pauses follow what is being made, not stroke counts: a ten-stroke pass that sets the tree's
    silhouette gets a look, and a thousand strokes of leaves get one.

On the finished squirrel, five reviewers took 17 s and cost $0.12. They agreed on the flat, pasted-on
squirrel and the mechanical dashes on the trunk. The blurred view alone found that the flat
shoreline and the upright trunk cut the picture into stiff, equal blocks.

After "trunk and limbs" (10 strokes, at stroke 1,506 of 4,560), taking stock found
the problems that are still there at the end: the trunk's zipper of dashes, branches of
even width with blunt ends, the trunk's flat, sawn-off top, and the hard bands behind.

**How `when.py` got here.** Two earlier versions chose pauses by numbers. `compare_pauses.py` tested
them on the squirrel against pauses at fixed intervals and at random.
- **The setup:** each schedule has the same number of pauses, and stock is taken twice at each.
- **What it measures:** the squirrel is a fixed script, so nothing is corrected. It measures what a
  pause is for: catching problems early.
- **The judge:** a separate reviewer sees only the finished painting, never the schedule. For each
  issue found at a pause, it says whether the issue is still there at the end.
- **What is counted:**
  - *Persistent:* the issue is still there at the end, so it was worth catching.
  - *Passing:* later painting resolved it, so the look was wasted.
  - *Head start:* for each persistent place, counted at its first sighting, the share of the
    painting still to come; summed for each run.

| Version | Schedule | Issues | Persistent | Places, per run | Passing | Head start, per run |
|---|---|---|---|---|---|---|
| 1: a weighted score, 6 pauses ($5.80) | `when.py` | 136 | 102 (75%) | 20, 21 | 34 | 11.8, 13.5 |
| | fixed | 150 | 105 (70%) | 21, 21 | 45 | 11.3, 12.7 |
| | random | 122 | 63 (52%) | 18, 17 | 59 | 9.7, 9.5 |
| 2: no look inside the first pass or right after another, 4 pauses ($3.76) | `when.py` | 96 | 79 (82%) | 19, 21 | 17 | 9.0, 10.7 |
| | fixed | 89 | 63 (71%) | 16, 20 | 26 | 7.4, 11.2 |
| | random | 87 | 61 (70%) | 16, 16 | 26 | 8.8, 7.7 |

- **Looks inside the block-in are mostly wasted.** In the first 900 strokes, 0 to 56% of each look's
  issues were still there at the end. After the first pass ended, 42 to 100% were, usually 60 to 85%.
- **Version 2 wastes fewer looks** (82% persistent) and finds the most places. Its head start
  overlaps with fixed intervals' within run-to-run noise.
- **What both versions point to:** the useful pauses were the ends of passes, the completed
  intentions. Version 3, the present one, pauses only there. It has not been measured against the
  others yet.

The next steps:
- **Test on a Claude-painted Monet,** written as intentions with their own checks, where passes differ
  in size more than the squirrel's.
- **Correct the problems** found at each pause and judge the result, rather than only counting issues.
- **Which views earn their place?** Count which views find problems the others miss.

The skill `take-stock` tells painters how to use it. Taking stock looks only at the image. How a painting is *described* is checked separately, while writing it: `tools/pal/too_exact.py` reads an intention's PAL and says where it is written more like a machine than a hand (no freedom, one handling or brush size throughout, ruled or gridded marks).

## Regression baseline

`baseline/squirrel/` is the v1 squirrel, unchanged:
- its generator and six plans;
- v1's render;
- the same painting as PAL;
- v2's preview, compared with v1's render.

Every stage is tested on it, and generated files (toolpaths, execution results, recordings) are rebuilt from it rather than committed.

## Steps

| Step | Status | Proves |
|---|---|---|
| 0. Skeleton, baseline, rules | Done | The baseline's generator writes the same plans without v1 code. |
| 1. PAL | Done | The squirrel fully in PAL: 4,560 strokes matching v1's canvas state exactly. |
| 2. Preview: PAL → PNG | Done | Claude can look again, at real brush marks (MyPaint). The squirrel comes through intact (a sanity check against v1's render; see the baseline's README). |
| 3. Planner: PAL + studio → toolpath | Done | Every stroke in PAL order; continuous across canvas, palette and workspace frames to 0.05 mm. |
| 4. Robot adapter: Franka Panda, in Rerun | In progress | The toolpath on a physics-simulated Panda, recorded for Rerun, with an execution result. The first 2 minutes: every stroke touched, every dip reached, 1.5 mm mean error. |
| 5. Swap the robot: UR5e | | No change to PAL, the planner or the generators. |
| 6. The loop and beyond | | Claude's paint, look and correct loop over these stages; a real studio from `environment/capture/`; the Unitree G1 humanoid; a real robot through ROS 2. |

## Known issues

- **Long runs drift.** Over the whole squirrel (85 minutes of arm time), the Panda degrades after a clean start: 3,846 of 4,583 strokes touched, 44 of 66 dips reached, a mean error of 37 mm. The likely cause is the warm-started solver settling into poor arm poses over many dips; not yet diagnosed.
- **No contact physics by default.** Collisions are off; "touching" is the tip within 1 mm of the surface. An experiment, `run.py --spring S`, makes the bristles a spring touching the canvas under contact physics, S times stiffer than a real brush with friction S times lower, so the bend and drag match a real brush while the push is large enough to sense. On the squirrel's first 2 minutes:

  | S | Contact kept | Bend, median (95%) | Force as a real brush feels it, median (95%) |
  |---|---|---|---|
  | 1 (real stiffness) | 18% | 2.0 mm (13.9 mm) | 1.23 N (29.5 N) |
  | 20 | 97% | 1.7 mm (2.0 mm) | 0.17 N (0.20 N) |
  | 50 | 98% | 1.4 mm (1.9 mm) | 0.14 N (0.19 N) |

  - **At real stiffness the brush bounces:** it loses contact and bottoms out on the ferrule. The simulated bristles weigh 20 g, far more than real ones, so they spring far too slowly.
  - **S = 20 is steady**, with forces inside the estimated 0.05 to 0.5 N.
  - **At S = 50 the arm itself starts to yield to the push,** so the bend falls short of the 2 mm press.
  - **Error along the surface is 2.4 mm,** against 1.5 mm for the rigid brush.
  - **Peaks up to 4 N** (as a real brush feels it) came from the planner's straight-down touch-down at 400 mm/s. The planner now slows to 20 mm/s for the last 5 mm. On the same 24 strokes at S = 20:

    | Touch-down | Force max | Contact kept | Error, mean | Error, max | Failures |
    |---|---|---|---|---|---|
    | plunge at 400 mm/s | 4.11 N | 97% | 2.4 mm | 113.5 mm | 14 |
    | last 5 mm at 20 mm/s | 0.30 N | 99% | 1.3 mm | 23.1 mm | 6 |

    The rigid brush's mean error is unchanged, at 1.52 mm.
- **The web viewer is heavy.** Rerun's browser viewer struggles with a recording of the whole painting (92 MB). Two minutes (10 MB) loads; Rerun's native viewer would handle more.
- **The preview has no canvas texture,** so a dry stroke cannot skip over the grain as real dry brush does, and a flat soft brush and a filbert paint alike.

## Where it happens: the environment

Painting is the first task of one project; `environment/` is where it happens. `environment/capture/` turns an iPhone scan into a MuJoCo model of the room and tests the Panda's reach in it, with the same robot, versions and tools (MuJoCo 4.1.0, mink 1.4.0, the Menagerie Panda at `526cc49`). The **studio** file is the hand-off between the two parts: its `find_surface.py` already finds the whiteboard or canvas in a scan, and writing that out as a studio file (the canvas pose in the room) is the next link. Until then, the planner uses the hand-written `contracts/studio/easel.studio.json`. The parts share contracts and pinned tools, never code.

## Ports

| Port | Used by |
|---|---|
| 9090, 9876 | painting: Rerun's web viewer and its data server |
| 8772 | environment (capture): MuJoCo Studio (and the ngrok tunnel, while shared) |

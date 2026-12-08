# Painting v2: architecture

v1 (tag `v1-poc`) proved the loop: Claude writes a painting as stroke plans, something paints them, Claude looks at the result and corrects it. v2 keeps that loop and its engineering, and rebuilds the rest from established open-source tools as independent stages joined by **contracts**: files with a published, versioned schema that any tool can produce or consume.

## Stages and contracts

```
generators ──► PAL ──┬──► preview ──► PNG                          (Claude looks at it)
 (input)             │
                     └──► planner ──► toolpath ──► robot adapter ──┬──► execution result
                             ▲                                     └──► Rerun recording ──► viewer
                          studio
```

| Stage | Reads | Writes | Built on | Where |
|---|---|---|---|---|
| **Generators** (the input) | a request | PAL | Claude, painter agents and skills, seeded scripts such as the squirrel's `generate.py` | `.claude/`, `baseline/` |
| **Preview** | PAL | PNG | Cairo (pycairo), from Debian | `tools/preview/` |
| **Planner** | PAL, studio | toolpath | Python's standard library | `tools/planner/` |
| **Robot adapter: Franka Panda** | toolpath (with its studio), PAL (for colours) | execution result, Rerun recording | MuJoCo 4.1.0, the Panda from MuJoCo Menagerie (commit `526cc49`), mink 1.4.0, rerun-sdk 0.45.0 | `tools/robot-panda/` |
| **Take stock** | a PNG of the painting (and a PAL, to choose when) | what fresh reviewers saw in each view; where to pause | Pillow; Claude Code (`claude -p`), one fresh call per view | `tools/take-stock/` |
| **Viewer** | Rerun recording | (a view in the browser) | Rerun's web viewer | the `viewer` service |
| **Schema check** | any contract | ok, or the errors | check-jsonschema 0.40.0 | `tools/schema-check/` |

Each stage is a small command-line tool that reads contract files and writes the next one, run as a `docker compose` service (`compose.yaml`). Upstream versions are pinned, so upgrading is a version bump. No stage knows how another is implemented. The custom code is glue only: about 100 lines per stage.

## The contracts

| Contract | Spec | Schema | Says |
|---|---|---|---|
| **PAL** | `contracts/pal/PAL.md` | `pal-1.schema.json` | The intended painting: canvas, paints, brushes, passes of strokes. |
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

Each contract has its version in its files (`"pal": "1.1"`). A new optional field is a minor version (PAL 1.1 added a dab's `angle`). Anything else is a new major version with a new schema file, and readers refuse majors they do not know. All four are checked with `check-jsonschema`. Checks a schema cannot express, such as whether a stroke's paint exists, belong to the stage that reads the file.

## Taking stock: changing how the painting is seen

A painter steps back, squints, tilts their head or checks a mirror: the painting stays the same and
the way of seeing changes, which breaks the habit of seeing what was meant. `tools/take-stock/` does
the same:
- `take_stock.py` takes the current painting (a PNG) in. For each of five ways of looking (fresh,
  tilted, blurred, mirrored, small), in parallel, it transforms the current painting (`views.py`,
  in memory) and asks a separate Claude call about that one view. Each call gets one image and a
  two-line prompt: no brief, no history, no tools and no project files.
- Each reviewer's notes are mapped back onto the painting and grouped by place. A note seen only in
  a changed view is a discovery.
- `when.py` decides when to pause. It scores the value of looking again (a pass finished, a move
  from broad to fine, strokes changing less and less, the robot going wrong, how much is new) against
  a cost. Its weights are guesses.

On the finished squirrel, five reviewers took 17 s and cost $0.12. They agreed on the flat, pasted-on
squirrel and the mechanical dashes on the trunk. The blurred view alone found that the flat
shoreline and the upright trunk cut the picture into stiff, equal blocks.

**Do `when.py`'s pauses beat fixed or random ones?** `compare_pauses.py` tests this on the squirrel.
- **The setup:** three schedules of 6 pauses each (`when.py`'s, evenly spaced, and random). Stock is
  taken twice at each pause, because reviewers vary from run to run.
- **What it measures:** the squirrel is a fixed script, so nothing is corrected at a pause. Instead
  it measures what a pause is for, which is catching problems early.
- **The judge:** a separate reviewer sees only the finished painting and never knows the schedule.
  For each issue found at a pause, it says whether the issue is still there at the end.
- **What is counted:**
  - *Persistent:* the issue is still there at the end, so it was worth catching.
  - *Passing:* later painting resolved it, so the look was wasted.
  - *Head start:* for each persistent place, counted at its first sighting, the share of the
    painting still to come; summed for the schedule.

Results, summed over both runs ($5.80 in all):

| Schedule | Issues found | Persistent | Places | Passing | Head start |
|---|---|---|---|---|---|
| `when.py` | 136 | 102 (75%) | 20, 21 | 34 | 11.8, 13.5 |
| Fixed intervals | 150 | 105 (70%) | 21, 21 | 45 | 11.3, 12.7 |
| Random | 122 | 63 (52%) | 18, 17 | 59 | 9.7, 9.5 |

- **`when.py` and fixed intervals tie.** They catch the same number of real problems as early as each
  other; the gaps are within run-to-run noise. `when.py` wastes fewer looks. Random is clearly worse.
- **This is not yet a strong test.** The squirrel's passes are fairly even in size, so fixed
  intervals land near the ends of passes anyway, and there is only one random seed.
- **When the look happens matters more than the schedule's logic.** Looks in the first 900 strokes
  (still inside the block-in) found mostly passing issues: 0 to 56% of each look's issues were still
  there at the end. Looks after the first pass ended (about 1,500 strokes) found mostly persistent
  ones: 42 to 100%, usually 60 to 85%. Random lost because it put three of its six looks in the first
  900 strokes.
- **Two of `when.py`'s pauses were poor:**
  - Its pause at stroke 300, during the block-in, was low value.
  - Its pause at stroke 1506, ten strokes after the pause at 1496, saw the same places again.

The next steps:
- **Change `when.py`:** no pause before the first pass is done, and no pause soon after another.
- **Test on paintings that are less even:** a Claude-painted Monet, where the passes differ in size.
- **Correct the problems** found at each pause and judge the result, rather than only counting
  issues.
- **Which views earn their place?** Count which views find problems the others miss.

The skill `take-stock` tells painters how to use it.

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
| 2. Preview: PAL → PNG | Done | Claude can look again. 14.8/255 mean pixel difference from v1 (7.5 seen from across a room). |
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
- **The preview's dry brush** looks mechanical (dashes with square ends).

## Where it happens: the environment

Painting is the first task of one project; `environment/` is where it happens. `environment/capture/` turns an iPhone scan into a MuJoCo model of the room and tests the Panda's reach in it, with the same robot, versions and tools (MuJoCo 4.1.0, mink 1.4.0, the Menagerie Panda at `526cc49`). The **studio** file is the hand-off between the two parts: its `find_surface.py` already finds the whiteboard or canvas in a scan, and writing that out as a studio file (the canvas pose in the room) is the next link. Until then, the planner uses the hand-written `contracts/studio/easel.studio.json`. The parts share contracts and pinned tools, never code.

## Ports

| Port | Used by |
|---|---|
| 9090, 9876 | painting: Rerun's web viewer and its data server |
| 8772 | environment (capture): MuJoCo Studio (and the ngrok tunnel, while shared) |

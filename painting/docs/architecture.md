# Painting: architecture

Prompt → sketch → PNG or robot. Claude Code, as a painter agent, decides the painting and writes it as a sketch in SVG: shapes, colours, and how each is painted. It never writes JSON or single strokes: a tool expands the sketch into strokes (PAL), and two scripts paint those.

```
prompt ──► Claude (monet agent) ──► sketch (SVG) ──► tools/sketch.py ──► PAL ──┬──► tools/paint.py ──► PNG
                                                                              └──► tools/robot.py ──► Rerun recording
                                                                                         ▲
                                                                                      studio (canvas, palette, robot)
```

The aim is a robot that paints the way a painter makes decisions, not one that reproduces an image exactly:
- **Precision in execution:** the physics (bristles, contact, force) believable, not to the last decimal.
- **Freedom in expression:** a stroke is an intention with room around it; how much room is the painter's choice.
- **Feedback in creation:** when an intention is complete, step back, look, and keep, build on or correct it.

The judgement lives in the agent (`.claude/agents/monet.md`: the manner in a paragraph, the sketch's vocabulary, the steps) and in skills it opens when a painting needs them (`.claude/skills/`: the manner and the hour in depth, brushwork, the palette, judging, stepping back with fresh eyes). Nothing is preloaded. The code only does what needs code.

## What's where

| Part | What it does | Built on |
|---|---|---|
| `contracts/pal/` | PAL: the intended painting, in a painter's terms. Ours, still being shaped, no version yet. | JSON Schema |
| `contracts/studio/` | A studio: where the canvas, palette and robot are (mm, z up). The hand-off from the environment. | JSON Schema |
| `tools/sketch.py` | Sketch (SVG) → PAL: one pass per group; each shape painted as a wash, broken strokes, dabs or a line, with its brush, colours and handling | svgelements (reads SVG), Shapely (clips rows, places marks) |
| `tools/paint.py` | PAL or sketch → PNG, painted with real brushes; `--views` writes it turned, blurred, mirrored and small | libmypaint (MyPaint's brush engine) and its brushes, via `mypaint.py`; Pillow |
| `tools/robot.py` | PAL or sketch + studio → the Panda paints it under physics, recorded for Rerun; prints how it went | MuJoCo 4.1.0, mink 1.4.0, the Menagerie Panda (`526cc49`), rerun-sdk 0.45.0 |
| `tools/plan.py` | For robot.py: where the brush tip goes, and when | Python |
| `tools/realize.py` | Places each stroke within its pass's `freedom`, the same way (seed) for paint.py and robot.py | Python |
| `tools/too_exact.py` | Says where a PAL is described more like a machine than a hand | Python |
| `tools/v1_to_pal.py` | Converts v1's plans (the baseline) to PAL | Python |

One Docker image (`Dockerfile`) runs all of it: `docker compose run --rm painting python tools/<script>.py`. A second service, `viewer`, is Rerun's web viewer on the same image.

## PAL

It describes **the intended painting**, not robot motion: no robots, joints or timing, so the same painting works on any embodiment (`contracts/pal/PAL.md`).
- **Frame:** millimetres; origin at the canvas's top-left corner, x right, y down.
- **Content:** canvas, paints (colour, optional pigment recipe), brushes (shape, bristle, size), passes of strokes.
- **A pass is one intention:** `name` (what it sets out to do), `check` (what completing it means), `freedom` (tight, some, loose).
- **A stroke** follows a path, a dab touches a point, a fill covers an area; each has a paint, a brush, an opacity, a technique (normal, dry, glaze), and its handling: pressure (light, medium, heavy), start (touch or press), end (lift or taper).

## Speed

Prompt to PNG for one prompt ("a lighthouse on a rocky point at dusk"), measured on 8 December 2026:

| Painter | Total | Writing the PAL | Strokes | Cost |
|---|---|---|---|---|
| Opus, default effort | 2 min 14 s | 92 s | 92 | $0.66 |
| Opus, low effort | 56 s | about 40 s | 42 | $0.41 |
| Sonnet | 48 s | about 30 s | 38 | $0.24 |
| Haiku | 41 s | about 26 s | 34 | $0.02 |
| Opus, low effort, with the PAL essentials in the agent | 36 s | 22 s | 22–23 | |
| **Opus, low effort, writing a sketch (the default now)** | **35 s** | **21 s (3.4 KB of SVG)** | **1,799** | **$0.21** |

- **The bottleneck is the model writing the painting,** not the code: rendering takes 3–4 s (about 1.5 s of it starting the container), the robot simulates two minutes of painting in about 10 s.
- **Effort is set in two places, and they behave differently.** `effort: low` in the agent's front matter applies when Monet runs as a subagent; it did not apply when Monet ran as the whole session (`claude --agent monet`: 95 s, as if at the default). For whole sessions in `painting/`, the default is `"effortLevel": "low"` in `painting/.claude/settings.json`. Both are set.
- **Writing every stroke as JSON was the waste.** At low effort it made the painting sparse (22 strokes, crude). As a sketch, the same 21 s of writing becomes 1,799 strokes of broken colour (`paintings/lighthouse/`): Claude decides, the tool expands. The robot paints the sketch better too (first 2 minutes: 25 of 25 strokes, 0.4 mm mean error), as short strokes are easier to follow than long bands.
- **The agent no longer preloads its skills** (about 1,230 lines at every start); it carries the essentials and opens a skill when it needs one.
- **Not yet:** under 10 s to write the plan. Writing the sketch takes about 21 s, including Claude's start and its thinking.

## The robot

`robot.py` plans the brush tip's path (lift, travel, a gentle touch-down at 20 mm/s for the last 5 mm, dips in each paint's well), then follows it with the Panda: mink's inverse kinematics every 10 ms, the Panda's position actuators under MuJoCo physics, with gravity compensation and velocity feedforward. Its choices are documented at the top of the script.

The bristles are a spring under contact physics, so touching is real contact. A real brush pushes back with a fraction of a newton, too little for the simulation to hold steady, so the spring is 20 times stiffer and its friction 20 times lower: the same bend and drag, with a push large enough to sense. On the squirrel's first 24 strokes it keeps contact 99% of the time at 0.17 N as a real brush would feel it. The arm presses about 2 mm past the surface, within ±10%, drifting smoothly through each stroke, as a hand does.

## The environment

`environment/capture/` turns an iPhone scan into a MuJoCo model of the room, finds the canvas in it, and writes the studio (`studio.py` → `environment/capture/studios/whiteboard.studio.json`): the canvas centred on the scanned whiteboard, the palette on the desk, the robot where it stands. `robot.py` paints there, and with `--room` inside the room's model. The environment folder is mounted read-only into the painting image.

## Baseline

`baseline/squirrel/` is the v1 squirrel, unchanged: its generator and plans, v1's render, the same painting as PAL, and v2's preview. The tests run on it. Comparing v2's preview with v1's render is only a sanity check that the painting came through intact; v1's render is not the truth.

## Known issues

- **Long runs drift.** After a clean first minute the arm's error grows (at the whiteboard, a 9.5 mm mean over two minutes; over the whole squirrel, 3,846 of 4,583 strokes touched, a 37 mm mean). The likely cause is the warm-started solver settling into poor arm poses; not yet diagnosed.
- **The robot doesn't use stroke handling yet:** every stroke at one speed and depth, whatever its pressure, start and end.
- **The preview has no canvas texture,** so a dry stroke can't skip over the grain.
- **Rerun's web viewer is heavy** for a whole painting (92 MB); two minutes (10 MB) loads.

## Ports

| Port | Used by |
|---|---|
| 9090, 9876 | painting: Rerun's web viewer and its data |
| 8772 | environment: MuJoCo Studio |

# Move with Claude

Claude Code as the harness for embodied AI: Claude plans and acts, and a robot carries it out in a real place. The first task is painting. A sibling to [Craft with Claude](https://github.com/nathanverrill/craft-with-claude), which does the same for Minecraft.

It is one project in two parts: **where** the robot works, and **what** it does there.

```
environment/  the place           an iPhone scan -> a MuJoCo model of the room, its painting surface found,
                                  the robot's reach tested in it
      │
      │  studio: where the canvas and palette are
      ▼
painting/     the first task      prompt -> Claude writes the painting in PAL -> a PNG painted with real brushes,
                                  or a simulated Franka Panda painting it with a brush
```

Both parts use the same robot (the Franka Panda from MuJoCo Menagerie), the same simulator (MuJoCo) and the same pinned tools. They pass each other only contract files; the studio file is the hand-off. Later tasks, such as drones, would join as further parts in the same environment.

| Part | What it is | Status |
|---|---|---|
| [`environment/`](environment/) | The place: [`capture/`](environment/capture/) turns an iPhone scan into a MuJoCo model, finds a whiteboard or canvas in it, tests the Panda's reach, and writes the studio painting works from | Working: a scanned whiteboard with the Panda in front of it; painting runs end to end in it |
| [`painting/`](painting/) | The first task: a painter agent writes PAL; `paint.py` makes a PNG with MyPaint's brushes, `robot.py` has the Panda paint it in MuJoCo, watched in Rerun | The Panda, with a sprung brush, paints the start of a painting cleanly at the scanned whiteboard; long runs drift |

Everything runs in Docker as one project: `docker compose run --rm <service> ...` from the repo root (`compose.yaml` includes both parts).

## Painting

[![A red squirrel on a branch of an autumn tree, painted by Claude in Monet's manner](painting/baseline/squirrel/v1-render.jpg)](painting/)

*"Paint and share a Squirrel in a tree in the style of Monet"*

Claude Code, as a painter agent with skills, writes a painting in PAL, the Painting Action Language (ours), one intention at a time, the way a painter decides: each stroke with room for the hand and its brush and handling in a painter's terms, stepping back to look with fresh eyes. Two scripts turn PAL into a PNG painted with MyPaint's real brushes, or into a simulated Franka Panda painting it in MuJoCo, watched in Rerun. The squirrel above, from the first proof of concept (tag `v1-poc`), is the baseline every change is tested on. **[Read the painting README](painting/README.md).**

## Environment

Scan the room with an iPhone and see it in MuJoCo, with the Panda placed in it and its reach tested against the painting surface. **[Read the capture README](environment/capture/README.md).**

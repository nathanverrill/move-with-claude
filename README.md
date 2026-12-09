# Move with Claude

Claude Code as the harness for embodied AI: Claude plans and acts, and a robot carries it out in a real place. The first task is painting. A sibling to [Craft with Claude](https://github.com/nathanverrill/craft-with-claude), which does the same for Minecraft.

It is one project in two parts: **where** the robot works, and **what** it does there.

```
environment/  the place           an iPhone scan -> a MuJoCo model of the room, its painting surface found,
                                  the robot's reach tested in it
      │
      │  studio: where the canvas and palette are
      ▼
painting/     the first task      a painting in PAL, one intention at a time -> previewed with real brushes,
                                  taking stock after each -> the brush's motion (toolpath)
                                  -> a simulated Franka Panda paints it -> what it actually did
```

Both parts use the same robot (the Franka Panda from MuJoCo Menagerie), the same simulator (MuJoCo) and the same pinned tools. They pass each other only contract files; the studio file is the hand-off. Later tasks, such as drones, would join as further parts in the same environment.

| Part | What it is | Status |
|---|---|---|
| [`environment/`](environment/) | The place: [`capture/`](environment/capture/) turns an iPhone scan into a MuJoCo model, finds a whiteboard or canvas in it, tests the Panda's reach, and writes the studio painting works from | Working: a scanned whiteboard with the Panda in front of it; painting runs end to end in it |
| [`painting/`](painting/) | The first task: PAL, preview with MyPaint's brushes, taking stock, planner, and a robot adapter for the Panda in MuJoCo, watched in Rerun | v2 under way: Claude paints intention by intention and takes stock after each; the simulated Panda, with a sprung brush, paints the start of the squirrel cleanly; long runs drift |

Everything runs in Docker as one project: `docker compose run --rm <service> ...` from the repo root (`compose.yaml` includes both parts).

## Painting

[![A red squirrel on a branch of an autumn tree, painted by Claude in Monet's manner](painting/baseline/squirrel/v1-render.jpg)](painting/)

*"Paint and share a Squirrel in a tree in the style of Monet"*

Claude Code writes a painting in PAL, the Painting Action Language (ours), one intention at a time, the way a painter decides: each with room for the hand (freedom) and its brush and handling in a painter's terms. It previews each with MyPaint's real brushes, steps back to take stock with fresh eyes, and keeps, builds on or corrects what came out. Then it plans the brush's motion for the studio and has a simulated Franka Panda paint it in MuJoCo, watched in Rerun. Each stage is an open-source tool in its own container, joined to the next by a contract, so the renderer, simulator, robot or viewer can be swapped on its own. The squirrel above, from the first proof of concept (tag `v1-poc`), is the regression case every stage is tested on. **[Read the painting README](painting/README.md).**

## Environment

Scan the room with an iPhone and see it in MuJoCo, with the Panda placed in it and its reach tested against the painting surface. **[Read the capture README](environment/capture/README.md).**

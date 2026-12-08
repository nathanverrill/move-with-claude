# Move with Claude

Claude Code as the harness for embodied AI: Claude plans and acts, and a robot carries it out in a real place. The first task is painting. A sibling to [Craft with Claude](https://github.com/nathanverrill/craft-with-claude), which does the same for Minecraft.

It is one project in two parts: **where** the robot works, and **what** it does there.

```
environment/  the place           an iPhone scan -> a MuJoCo model of the room, its painting surface found,
                                  the robot's reach tested in it
      │
      │  studio: where the canvas and palette are
      ▼
painting/     the first task      a painting in PAL -> preview -> the brush's motion (toolpath)
                                  -> a simulated Franka Panda paints it -> what it actually did
```

Both parts use the same robot (the Franka Panda from MuJoCo Menagerie), the same simulator (MuJoCo) and the same pinned tools. They pass each other only versioned contract files; the studio file is the hand-off. Later tasks, such as drones, would join as further parts in the same environment.

| Part | What it is | Status |
|---|---|---|
| [`environment/`](environment/) | The place: [`capture/`](environment/capture/) turns an iPhone scan into a MuJoCo model, finds a whiteboard or canvas in it, and tests the Panda's reach | Working: a scanned whiteboard with the Panda placed in front of it, viewed in the browser |
| [`painting/`](painting/) | The first task: PAL, preview, planner, and a robot adapter for the Panda in MuJoCo, watched in Rerun | v2 under way: the simulated Panda paints the start of the squirrel cleanly; long runs drift |

Everything runs in Docker as one project: `docker compose run --rm <service> ...` from the repo root (`compose.yaml` includes both parts).

## Painting

[![A red squirrel on a branch of an autumn tree, painted by Claude in Monet's manner](painting/baseline/squirrel/v1-render.jpg)](painting/)

*"Paint and share a Squirrel in a tree in the style of Monet"*

Claude Code writes a painting in PAL, the Painting Action Language, previews it to look at and correct it, plans the brush's motion for the studio, and has a simulated Franka Panda paint it in MuJoCo, watched in Rerun. Each stage is an open-source tool in its own container, joined to the next by a versioned contract, so the renderer, simulator, robot or viewer can be swapped on its own. The squirrel above, from the first proof of concept (tag `v1-poc`), is the regression case every stage is tested on. **[Read the painting README](painting/README.md).**

## Environment

Scan the room with an iPhone and see it in MuJoCo, with the Panda placed in it and its reach tested against the painting surface. **[Read the capture README](environment/capture/README.md).**

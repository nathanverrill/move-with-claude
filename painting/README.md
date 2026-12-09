# Painting

Claude Code paints. It writes a painting as a description in PAL, one intention at a time, previews it with real brushes, steps back to take stock, and corrects it; then a robot, simulated for now, paints it with a brush.

Painting is the first task of Move with Claude; it happens in the [environment](../environment/), a real place modelled in MuJoCo. This is **v2**: built step by step from established open-source tools, as independent stages joined by contracts, so any stage (the renderer, the simulator, the robot, the viewer) can be swapped without touching the others. See [the architecture](docs/architecture.md). The first proof of concept is at the tag `v1-poc`.

![The baseline: a red squirrel on a branch of an autumn tree, painted in v1](baseline/squirrel/v1-render.jpg)

> "Paint and share a Squirrel in a tree in the style of Monet"

That painting from v1 is the [baseline](baseline/squirrel/): every stage of v2 is tested on it. [A rowing boat under a willow](paintings/rowing-boat/) is the first painting made intention by intention, with its journal of every pause.

## How Claude paints

The `monet` agent (`.claude/agents/`) works with its skills (`.claude/skills/`):
- **What to paint and how to see it:** `monet-principles`, `monet-light`, `monet-review`, `art-direction-brief`.
- **How each stroke is made:** `brushwork` (brush, pressure, start, end, technique, in a painter's terms), `paint-and-palette` (paints and mixing).
- **When to step back and how:** `take-stock`.
- **For the robot, not the painter:** `robot-brushwork` (press depths, speeds, touch-down).

Each intention is one pass of [PAL](contracts/pal/PAL.md), our Painting Action Language: what it sets out to do, what completing it means (`check`), how freely its strokes may land (`freedom`), and every stroke's brush and handling. Then:

1. **Check how it is described** (free, instant): `python3 tools/pal/too_exact.py my.pal.json` says where it reads more like a machine than a hand.
2. **Realize it** into one painting (each stroke placed within its freedom): `docker compose run --rm planner python tools/realize/realize.py my.pal.json my.realized.pal.json --seed 1`
3. **Preview it** with MyPaint's brushes: `docker compose run --rm preview python3 tools/preview/render.py my.realized.pal.json my.png`
4. **Take stock** when the intention is complete: `python3 tools/take-stock/take_stock.py my.png my.stock.json` (on the host; about 20 s and $0.20). Fresh reviewers each see the whole painting one way, and one says whether it looks like AI slop. The painter keeps, builds on, corrects, or sets notes aside.

[The brush sheet](docs/brush-sheet.png) shows each brush and handling as the preview paints it.

## Running the stages

You need [Docker](https://www.docker.com/products/docker-desktop/). From `painting/` (the first run of each stage builds its image):

```sh
B=baseline/squirrel

# 1. the painting, in PAL: check it against its schema
docker compose run --rm schema-check --schemafile contracts/pal/pal.schema.json $B/squirrel.pal.json

# 2. preview it: PAL -> PNG (and, as a sanity check, side by side with v1's render)
docker compose run --rm preview python3 tools/preview/render.py $B/squirrel.pal.json $B/v2-preview.png
docker compose run --rm preview python3 tools/preview/compare.py $B/v1-render.png $B/v2-preview.png $B/v1-v2-side-by-side.jpg

# 3. plan the brush's motion for a studio: PAL -> toolpath
docker compose run --rm planner python tools/planner/plan.py $B/squirrel.pal.json contracts/studio/easel.studio.json $B/squirrel.toolpath.json

# 4. paint it with a simulated Franka Panda: toolpath -> execution result + Rerun recording
docker compose run --rm robot-panda python tools/robot-panda/run.py $B/squirrel.toolpath.json $B/panda.execution.json $B/panda.rrd --until 120

# 5. watch it in Rerun's viewer
RRD=$B/panda.rrd docker compose up -d viewer
open "http://localhost:9090/?url=rerun%2Bhttp%3A%2F%2Flocalhost%3A9876%2Fproxy"
```

The squirrel has no `freedom`, so it is painted exactly and needs no realize step. In the viewer, `arm_time` is the timeline: play it, change the speed or scrub, and drag the 3D view to turn it. `--until 120` paints the first two minutes; leave it out for the whole squirrel (see the known issues in the architecture). `docker compose down` stops the viewer.

To find where a finished painting's intentions end (and render each one, to take stock of): `docker compose run --rm preview python3 tools/take-stock/when.py $B/squirrel.pal.json out/pauses.json --render out/stock`

## Painting in the scanned room

The environment's capture writes the scanned whiteboard room as a studio (`environment/capture/studios/whiteboard.studio.json`), and its room as a MuJoCo model (`environment/capture/out/`, built from your scan, out of git). The planner plans for that studio, and the robot paints standing on the desk in the room:

```sh
docker compose run --rm planner python tools/planner/plan.py $B/squirrel.pal.json /environment/capture/studios/whiteboard.studio.json out/whiteboard.toolpath.json
docker compose run --rm robot-panda python tools/robot-panda/run.py out/whiteboard.toolpath.json out/whiteboard.execution.json out/whiteboard.rrd \
    --until 120 --room /environment/capture/out/Whiteboard/Whiteboard/Whiteboard.xml
```

(`/environment` is the environment folder, mounted read-only into these two services.) The first 2 minutes: every stroke touched, every dip reached, 2.3 mm mean error.

To share a recording with one ngrok tunnel: `RRD=out/whiteboard.rrd docker compose up -d share`, then `ngrok http 9091`, and open `<address>/?url=<address>/recording.rrd`. The viewer and the recording come from one address; it takes about 20 s to load the first time.

Tests, by stage:

```sh
python3 -m unittest discover -s tools/pal
docker compose run --rm preview python3 -m unittest discover -s tools/preview
docker compose run --rm preview python3 -m unittest discover -s tools/take-stock
docker compose run --rm planner python -m unittest discover -s tools/realize
docker compose run --rm planner python -m unittest discover -s tools/planner
docker compose run --rm robot-panda python -m unittest discover -s tools/robot-panda   # needs step 3's toolpath
```

## Where it is

| Step | Status |
|---|---|
| 0. Skeleton, baseline and rules | Done |
| 1. [PAL](contracts/pal/PAL.md), the Painting Action Language | Done, and still being shaped: intentions, freedom, brushes and handling |
| 2. Preview: PAL → PNG with MyPaint's brushes | Done |
| 3. Planner: PAL + studio → [toolpath](contracts/toolpath/TOOLPATH.md) | Done: continuous across canvas, palette and workspace frames |
| 4. Robot adapter: Franka Panda in MuJoCo, shown in Rerun | In progress: a sprung brush under contact physics; the first 2 minutes paint cleanly (1.3 mm mean error); long runs drift |
| 5. Swap the robot: UR5e | |
| 6. Claude's paint, look and correct loop; a real studio from the [environment](../environment/); humanoid; real robot | Under way: intention by intention, taking stock after each; the robot paints in the scanned room, end to end |

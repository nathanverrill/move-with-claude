# Painting

Claude Code paints. It writes a painting as a description, renders it to look at and corrects it; then a robot, simulated for now, paints it with a brush.

Painting is the first task of Move with Claude; it happens in the [environment](../environment/), a real place modelled in MuJoCo. This is **v2**: built step by step from established open-source tools, as independent stages joined by contracts, so any stage (the renderer, the simulator, the robot, the viewer) can be swapped without touching the others. See [the architecture](docs/architecture.md). The first proof of concept is at the tag `v1-poc`.

![The baseline: a red squirrel on a branch of an autumn tree, painted in v1](baseline/squirrel/v1-render.jpg)

> "Paint and share a Squirrel in a tree in the style of Monet"

That painting from v1 is the [baseline](baseline/squirrel/): every stage of v2 is tested on it.

## Running it

You need [Docker](https://www.docker.com/products/docker-desktop/). From `painting/` (the first run of each stage builds its image):

```sh
B=baseline/squirrel

# 1. the painting, in PAL: check it against its schema
docker compose run --rm schema-check --schemafile contracts/pal/pal-1.schema.json $B/squirrel.pal.json

# 2. preview it: PAL -> PNG, and compare it with v1's render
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

A pass with a `freedom` (tight, some or loose) is an intention with room around each stroke; realize it into one painting before step 2, and a different seed gives another painting of the same intention. The squirrel has none, so it is painted exactly:

```sh
docker compose run --rm planner python tools/realize/realize.py my.pal.json my.realized.pal.json --seed 1
```

In the viewer, `arm_time` is the timeline: play it, change the speed or scrub, and drag the 3D view to turn it. `--until 120` paints the first two minutes; leave it out to paint the whole squirrel (about 6 minutes to compute; see the known issues in the architecture). `docker compose down` stops the viewer.

Tests, by stage:

```sh
python3 -m unittest discover -s tools/pal
docker compose run --rm preview python3 -m unittest discover -s tools/preview
docker compose run --rm planner python -m unittest discover -s tools/planner
docker compose run --rm planner python -m unittest discover -s tools/realize
docker compose run --rm robot-panda python -m unittest discover -s tools/robot-panda   # needs step 3's toolpath
docker compose run --rm preview python3 -m unittest discover -s tools/take-stock
```

Take stock of a painting (fresh reviewers, one view each; runs `claude -p` on the host), and find where to pause:

```sh
python3 tools/take-stock/take_stock.py out/stock/now.png out/stock/now.stock.json
docker compose run --rm preview python3 tools/take-stock/when.py $B/squirrel.pal.json out/stock/squirrel.pauses.json --render out/stock
```

## Where it is

| Step | Status |
|---|---|
| 0. Skeleton, baseline and rules | Done |
| 1. [PAL](contracts/pal/PAL.md), the Painting Action Language | Done: the squirrel in PAL, all 4,560 strokes |
| 2. Preview: PAL → PNG with MyPaint's brushes | Done: [v1 and v2 side by side](baseline/squirrel/v1-v2-side-by-side.jpg) |
| 3. Planner: PAL + studio → [toolpath](contracts/toolpath/TOOLPATH.md) | Done: continuous across canvas, palette and workspace frames |
| 4. Robot adapter: Franka Panda in MuJoCo, shown in Rerun | In progress: the first 2 minutes paint cleanly (1.5 mm mean error); long runs drift |
| 5. Swap the robot: UR5e | |
| 6. Claude's paint, look and correct loop; a real studio from the [environment](../environment/); humanoid; real robot | |

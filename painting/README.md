# Painting

Claude Code paints: from a prompt it writes a painting in PAL, our Painting Action Language, then either paints it with real brushes to look at (a PNG) or has a simulated Franka Panda paint it with a brush.

```
prompt ──► Claude (the monet agent and its skills) ──► PAL ──┬──► paint.py ──► PNG       (to look at)
                                                             └──► robot.py ──► recording (the arm painting it, in Rerun)
```

Painting is the first task of Move with Claude; it happens in the [environment](../environment/), a scanned room modelled in MuJoCo. See [the architecture](docs/architecture.md).

![The baseline: a red squirrel on a branch of an autumn tree, painted in v1](baseline/squirrel/v1-render.jpg)

The squirrel from the first proof of concept (tag `v1-poc`) is the [baseline](baseline/squirrel/) every change is tested on. [A rowing boat under a willow](paintings/rowing-boat/) was painted intention by intention, with a journal of every pause.

## Painting with Claude

Ask Claude Code, in `painting/`, to paint something ("paint a red rowing boat under a willow on a misty morning"). The `monet` agent (`.claude/agents/`) uses its skills (`.claude/skills/`):
- what to paint and how it should look: `art-direction-brief`, `monet-principles`, `monet-light`, `monet-review`;
- how each stroke is made: `brushwork` (brush, pressure, start, end, technique) and `paint-and-palette`;
- when and how to step back: `take-stock` (fresh eyes are standard subagents, each shown one view);
- for the robot side only: `robot-brushwork`.

## The two scripts

You need [Docker](https://www.docker.com/products/docker-desktop/). From `painting/`, one image runs everything (the first run builds it):

```sh
# PAL -> PNG, with MyPaint's brushes (--views also writes it turned, blurred, mirrored and small)
docker compose run --rm painting python tools/paint.py baseline/squirrel/squirrel.pal.json out/squirrel.png

# PAL + studio -> the Panda paints it (the first 2 minutes), recorded for Rerun
docker compose run --rm painting python tools/robot.py baseline/squirrel/squirrel.pal.json contracts/studio/easel.studio.json out/painting.rrd --until 120

# watch it
docker compose up -d viewer
open "http://localhost:9090/?url=rerun%2Bhttp%3A%2F%2Flocalhost%3A9876%2Fproxy"
```

For the scanned whiteboard, use the environment's studio, `/environment/capture/studios/whiteboard.studio.json` (and add `--room /environment/capture/out/Whiteboard/Whiteboard/Whiteboard.xml` to show the room). `docker compose down` stops the viewer.

Also: `tools/too_exact.py <pal>` says where a painting is described more like a machine than a hand; `tools/v1_to_pal.py` converts v1's plans. Tests: `docker compose run --rm painting python -m unittest discover -s tools`.

## Where it is

| | Status |
|---|---|
| PAL, the Painting Action Language | Ours, still being shaped: intentions, freedom, brushes and handling |
| PNG with MyPaint's brushes | Done |
| The Panda in MuJoCo, from PAL | Paints the start of a painting cleanly; long runs drift; it doesn't yet use each stroke's handling |
| The scanned room | The robot paints at the scanned whiteboard (the environment's studio) |
| Next | The drift; then stroke handling on the robot; a second arm (UR5e) |

# Painting

Claude Code paints: it writes a painting as a description, renders it to look at, and corrects it; then a robot, simulated for now, paints it with a brush.

This is **v2**, rebuilt step by step from established open-source tools as independent stages joined by contracts. See [the architecture](docs/architecture.md). The first proof of concept is at the tag `v1-poc`.

![The baseline: a red squirrel on a branch of an autumn tree, painted in v1](baseline/squirrel/v1-render.jpg)

> "Paint and share a Squirrel in a tree in the style of Monet"

That painting from v1 is the [baseline](baseline/squirrel/): every step of v2 is checked against it.

## Where it is

| Step | Status |
|---|---|
| 0. Skeleton, baseline and rules | Done |
| 1. PAL, the Painting Action Language: [spec](contracts/pal/PAL.md), schema, validation | Done: the squirrel in PAL, all 4,560 strokes |
| 2. Preview: PAL → PNG with Cairo | Done: [v1 and v2 side by side](baseline/squirrel/v1-v2-side-by-side.jpg) |
| 3. Planner: PAL + studio → [toolpath](contracts/toolpath/TOOLPATH.md) | Done: 9,298 segments, continuous across canvas, palette and workspace frames |
| 4. Robot adapter: Franka Panda in MuJoCo, shown in Rerun | Next |
| 5. Swap the robot: UR5e | |
| 6. Claude's paint, look and correct loop; sharing; humanoid; real robot | |

# Move with Claude: painting

Claude Code paints: prompt → PAL → PNG or robot. The painter is an agent with skills (`.claude/`); it writes the painting in **PAL**, our Painting Action Language. `tools/paint.py` paints PAL to a PNG with real brushes; `tools/robot.py` has a simulated Franka Panda paint it in a studio. Read `docs/architecture.md` before changing anything. v1, the proof of concept, is at the tag `v1-poc`.

## Rules

- **As simple as possible.** Judgement (what to paint, how to make a stroke, when to step back, fresh eyes) belongs in the agent and skills as instructions, using standard Claude Code tools and subagents. Code only for what needs code; no new service, container or pipeline stage unless it is needed.
- **One image, plain scripts.** `docker compose run --rm painting python tools/<script>.py`; the tools import each other as modules.
- **Open source first.** Use the established tool (MuJoCo, MuJoCo Menagerie, mink, Rerun, MyPaint) and write only the glue. Pin versions.
- **PAL stays a painter's description,** free of robots, simulators and timing. The studio is the only thing the environment hands to painting.
- **The baseline keeps working.** `baseline/squirrel/` is the regression case: `docker compose run --rm painting python -m unittest discover -s tools`.

## Running it

README.md has the commands. To watch a robot run: `RRD=<file.rrd> docker compose up -d viewer`, then open `http://localhost:9090/?url=rerun%2Bhttp%3A%2F%2Flocalhost%3A9876%2Fproxy` (without the `url` the viewer shows nothing). Generated files go in `out/` (gitignored).

## Painters

Painter agents (`.claude/agents/`, e.g. `monet`) hold a painter's technique as skills. The `painters` plugin (Dalí, Lichtenstein, Mondrian) writes look briefs and reviews.

**An artwork by name is that artwork; a technique is a technique.** "Paint the Mona Lisa" is that composition; say once if it is still under copyright (maker died less than 70 years ago). "In the style of" a painter is their technique on a new subject, not a copy.

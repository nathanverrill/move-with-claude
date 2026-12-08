# Move with Claude: painting (v2)

Claude Code paints: generators (Claude, painter agents and skills, scripts) write a painting in **PAL**, the Painting Action Language; independent stages preview it, plan the brush's motion, and run it on a robot, simulated for now. Read `docs/architecture.md` before changing anything: it defines the stages, the three contracts (PAL, toolpath, execution result), their coordinate frames, units and versions, and the steps.

v2 is being rebuilt step by step. v1, the proof of concept, is at the tag `v1-poc`: reference material, not a foundation.

## Rules for v2

- **Contracts first.** Stages talk only through contract files with versioned JSON Schemas (`contracts/`). PAL describes the intended painting and stays free of robots, simulators, viewers and timing.
- **Open source first.** Use the established tool for each stage (Rerun, MuJoCo, MuJoCo Menagerie, mink, `check-jsonschema`, ...) and write only the glue. Pin versions.
- **A stage is a small command-line tool** reading and writing contract files. Containerize where useful; add no service that is not needed.
- **The baseline must keep working.** `baseline/squirrel/` is the regression case: show each step working on it before the next step, and say what the step proves.
- **Stroke IDs travel.** Every PAL stroke ID is carried through the toolpath and the execution result.

## Painters

Painter agents (`.claude/agents/`, e.g. `monet`) hold a painter's technique as skills. They write paintings as PAL. The `painters` plugin (Dalí, Lichtenstein, Mondrian) writes look briefs and reviews.

**An artwork by name is that artwork; a technique is a technique.** "Paint the Mona Lisa" is that composition; say once if it is still under copyright (maker died less than 70 years ago). "In the style of" a painter is their technique on a new subject, not a copy.

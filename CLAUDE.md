# Move with Claude

POCs for embodied AI with Claude Code as the harness. Each capability is a self-contained folder at the repo root (`painting/` first; drones and others later) with its own README, code and any CLAUDE.md of its own. Keep shared code out until two POCs actually need it.

## Keep it simple

Do not over-engineer. Write the simplest code that does the job and is easy to read: fewer lines, fewer moving parts, a short script over a framework, no options nobody asked for. When you touch existing code, simplify it rather than add to it. Services run in Docker (`docker compose`). Know-how lives in agents (`.claude/agents/`), skills (`.claude/skills/`) and small scripts, as in [Craft with Claude](https://github.com/nathanverrill/craft-with-claude), not in big code or long instructions here.

## Use open source

Use existing open-source tools and libraries whenever possible: this is not an exercise in writing custom code. Before writing something, find what the robotics and embodied-AI community already uses for it (MuJoCo, MuJoCo Menagerie, mink, Rerun, LeRobot, viser, vpype, ...), use that, and write only the glue. Say which tool and why; ask before downloading it.

## Everything stays in the project

Anything made for this project lives in this project, inside the POC it belongs to: generators, scripts, plans, data and images. Never leave it in a scratchpad, `/tmp` or another folder, even for a one-off or a test; if it was worth writing, it is worth keeping where the next person (or session) will find it. Only what is private (passwords, tokens, tunnel addresses) or rebuilt on every run stays out of git, in a gitignored folder of the POC.

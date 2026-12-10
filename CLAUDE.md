# Move with Claude

One project: Claude Code as the harness for a robot that works in a real place. It has two parts, each a folder with its own README and CLAUDE.md:

- `environment/` is **where** the robot works. `environment/capture/` turns an iPhone scan into a MuJoCo model of the room, finds the painting surface, and tests the robot's reach.
- `painting/` is **what** it does, the first task: PAL, preview, planner, and robot adapter.

The parts pass each other only contract files. The studio file (where the canvas and palette are) is the hand-off from the environment to a task. Later tasks (drones and others) join as further parts in the same environment. `compose.yaml` at the root includes every part's services as one Docker project, `move-with-claude`. Keep code out of the root until two parts actually need it.

## Keep it simple

Do not over-engineer. Write the simplest code that does the job and is easy to read: fewer lines, fewer moving parts, a short script over a framework, no options nobody asked for. When you touch existing code, simplify it rather than add to it. Services run in Docker (`docker compose`): one image per part, with its tools as plain scripts and modules. **Never split work into many containers (a container per stage, per step or per tool) without asking first.** Know-how lives in agents (`.claude/agents/`), skills (`.claude/skills/`) and small scripts, as in [Craft with Claude](https://github.com/nathanverrill/craft-with-claude), not in big code or long instructions here.

## Use open source

Use existing open-source tools and libraries whenever possible: this is not an exercise in writing custom code. Before writing something, find what the robotics and embodied-AI community already uses for it (MuJoCo, MuJoCo Menagerie, mink, Rerun, LeRobot, viser, vpype, ...), use that, and write only the glue. Say which tool and why; ask before downloading it.

## Shared across the project

- **Every part stands alone.** A part never imports, mounts, builds on or reads files from another part, and never shares an image with one: any part may be deleted without breaking the rest. To reuse something, copy it into the part. Each part pins its own versions in its own image and upgrades them on its own. If copying ever becomes expensive, a versioned, published dependency that each part pins for itself keeps them independent; a path into another part never does.
- **Pins.** Pin exact versions. Take the newest stable release that has been out at least 7 days: the wait gives a broken or compromised release time to be caught. For Python itself, take the newest minor version every package in the part supports, usually the latest but one. Put any exception beside its pin with the reason, such as a newer release that breaks another package, or a tool that must keep up with an outside service. Bring a part's pins up to date whenever you work on it, and test it before you commit.
- **Ports:**
  - environment: 8772 (MuJoCo Studio);
  - painting: 9090 and 9876 (Rerun's viewer and its data).

  Pick a new port for a new service, and add it here.
- **ngrok:** a free account has one public address, so only one viewer can be shared at a time. Never add a second tunnel to the same address: ngrok then splits visitors between them.

## Everything stays in the project

Anything made for this project lives in this project, inside the part it belongs to: generators, scripts, plans, data and images. Never leave it in a scratchpad, `/tmp` or another folder, even for a one-off or a test; if it was worth writing, it is worth keeping where the next person (or session) will find it. Only what is private (passwords, tokens, tunnel addresses) or rebuilt on every run stays out of git, in a gitignored folder of the part.

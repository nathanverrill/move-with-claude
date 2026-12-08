# Move with Claude

POCs for embodied AI, using [Claude Code](https://claude.com/claude-code) as the harness: Claude plans and acts, and the things it controls move in the world. A sibling to [Craft with Claude](https://github.com/nathanverrill/craft-with-claude), which does the same for Minecraft.

Each capability lives in its own folder:

| Folder | What it is | Status |
|---|---|---|
| [`painting/`](painting/) | Painting: from strokes on a canvas to a robot arm with a brush | Working, in the browser |
| [`capture/`](capture/) | Capture: a room scanned with an iPhone, as a MuJoCo model, with a robot arm's reach tested in it | Working, in the browser |

More to come, such as drones and other things that move.

## Painting

[![A red squirrel on a branch of an autumn tree, painted by Claude in Monet's manner](painting/paintings/2026-12-08-squirrel-after-monet/canvas.jpg)](painting/)

*"Paint and share a Squirrel in a tree in the style of Monet"*

Claude Code paints on a canvas in your browser while you talk to it: the canvas on the left of the screen, Claude Code on the right, the painting hung at eye level beside your prompt. It plans each pass as brush strokes in millimetres, watches them go onto the canvas, takes a picture with `look` to see what it painted, and corrects it. You can share a watch-only link so others see it paint live. Every painting keeps the generator and stroke plans that paint it.

**[Read the painting README](painting/README.md)** to set it up: `cd painting && claude`, then say "Let's paint".

# Painting

Claude Code paints on a canvas in your browser, pass by pass, and looks at what it painted to correct it.

![A red squirrel sitting on a branch of an autumn tree, painted in short broken touches of gold, orange, green and violet, with a blue pond and a sunlit meadow behind it](paintings/2026-12-08-squirrel-after-monet/canvas.jpg)

> "Paint and share a Squirrel in a tree in the style of Monet"

Claude painted it in Monet's manner in 6 passes and 4,560 strokes, looking at the canvas after each pass: it undid and repainted the sky, the squirrel and the haze when they did not look right. The generator and stroke plans that paint it are in [its folder](paintings/2026-12-08-squirrel-after-monet/).

Put the browser on the left of your screen and Claude Code on the right. The canvas hangs centred on an eye-level line, the way a gallery hangs a painting; drag the "eye level" tab to the height of Claude Code's prompt so the painting and the conversation share one line of sight.

## Setting up

You need [Claude Code](https://claude.com/claude-code), [Docker](https://www.docker.com/products/docker-desktop/) running, and Python 3.

```sh
cd painting && claude
```

Then say:

> Let's paint

Then try:

> "Paint a harbour at dawn."

> "Make the sky warmer."

> "A still life with lemons, the way Mondrian would."

## How it works

- `python3 -m painter` is the bridge between Claude and the canvas: it checks a stroke plan and sends it to a small server in Docker, which keeps the painting in `app/out/canvas.json`.
- Painters are agents (`.claude/agents/`, starting with Monet) whose techniques are skills (`.claude/skills/`), as in Craft with Claude; `canvas-painting` is the skill for the canvas itself.
- The page paints each new pass stroke by stroke, with a bristle brush.
- `python3 -m painter look` asks the page for a picture of the canvas, which Claude reads to see its work.
- A hook puts each request on the wall label beside the canvas.
- Each painting is kept in `paintings/<date>-<name>/`: the generator and plans that paint it, and the finished canvas.

To let others watch, `app/scripts/share.sh` opens a watch-only link through [ngrok](https://ngrok.com) (installed and signed in). Viewers see the canvas paint live; only your computer can paint.

The canvas is in millimetres, so the same plans can drive a robot. `python3 -m painter perform <plans>` turns them into a motion path (the brush tip's position and height over time, lifting between strokes and dipping in the right well on a palette of every colour it uses) and shows an arm painting it on the page, with a Play button to watch it again. With `python3 -m painter start --3d`, the 3D button beside Play shows the same path in [MuJoCo](https://mujoco.org), the physics simulator used for robotics and embodied AI: a jointed arm, driven by a controller, painting at an easel, which you can turn and zoom by dragging and scrolling: the first step toward a controller for a humanoid painter.

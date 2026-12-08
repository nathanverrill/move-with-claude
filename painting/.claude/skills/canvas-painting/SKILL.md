---
name: canvas-painting
description: Use when painting on the browser canvas with python3 -m painter - the stroke-plan format, painting in passes, looking at the result, and where a painting's files go.
---

# Painting on the canvas

## The tools

Run from `painting/`. The canvas server runs in Docker; any command starts it.

- `python3 -m painter new --size 600x450 --ground <colour> --title "<title>"` - a fresh canvas (the old one goes to `app/out/history/`).
- `python3 -m painter paint <plan files...> --say "<what was asked>"` - one **pass** per file, in order. A bad line paints nothing and says why.
- `python3 -m painter look` - saves the canvas to `app/out/canvas.png`. **Read it**: that is how you see what you painted.
- `python3 -m painter perform <plan files...> --speed 10` - turns plans into a motion path (`motion.json` in the painting's folder: the brush tip's x, y and height in mm over time, lifting between strokes and dipping in the right colour's well on a palette left of the canvas; the wells are in the file too) and shows a two-joint arm painting it on the page. It does not change the painting. The page's Play button replays the last path, at the speed chosen beside it; Stop goes back to the painting. With the 3D view running (`painter start --3d`), the 3D button beside Play shows the same path played in MuJoCo: a jointed arm under physics, its controller solving inverse kinematics 50 ms ahead, painting the canvas wherever its brush tip touches. Drag the 3D view to turn it, scroll to zoom, double-click to reset. This is the step toward a controller for a robot painter.
- `python3 -m painter undo` takes away the last pass; `list` shows the passes; `palette` the pigments.
- `python3 -m painter status doing "<step>"` shows what you are doing on the wall label.

## A stroke plan

One instruction per line; millimetres from the top-left corner.

```
# sky                            the first '#' line names the pass; later ones are comments
brush cerulean/titanium-white:0.6 60 0.9 flat    COLOUR SIZE [OPACITY] [round|flat|dry|glaze]
wash 0 0 600 200                 x y w h: an area in overlapping horizontal strokes
stroke 20 40 200 35 380 50       through two or more points (curved through three or more)
dab 120 80 140 82                one short touch at each point
```

Colours: a pigment name, `#rrggbb`, or a mix: `a/b` is half and half, `a/b:0.25` a quarter of b.

## Painting in passes

1. Make the painting's folder first: `paintings/<YYYY-MM-DD>-<name>/` with `plans/`.
2. Pass by pass, big to small: ground and air, block-in of the big shapes, masses and values, then edges, detail and last light. One plan file per pass in `plans/`; paint each as soon as it is written, so the picture grows on the page.
3. `look` after the block-in and before finishing, and whenever unsure. Fix what is off with a new pass, or `undo` and repaint.
4. Finish: save the canvas as `canvas.jpg` in the folder (`sips -s format jpeg app/out/canvas.png --out <folder>/canvas.jpg`).

Many touches (foliage, broken colour, grass) are best written by a short `generate.py` in the folder, using `painter.generate`: `Generator(seed).touches(colours, n, area, size, ...)` with areas from `ellipse`, `band`, `union`, `minus`. Seed it, so it writes the same plans every time.

## What works

- Brush sizes: 30-80 mm for washes and block-in, 8-20 for masses, 1-5 for detail.
- A round stroke tapers, so a 3-5 mm stroke reads as a line, not a mass. Build a body (an animal, a figure) from thick overlapping strokes, then light and shadow.
- Short touches must be longer than they are wide, or they read as tiles.
- A low-opacity `wash` still shows its rectangular edge. For a veil of colour, use large round `glaze` strokes, which fade at their ends.
- Where two washes meet, lay a glaze across the seam.

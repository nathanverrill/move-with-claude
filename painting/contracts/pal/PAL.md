# PAL: the Painting Action Language

PAL describes **the intended painting**: what goes where, in which paint, with which brush, in which order. It does not describe how anything moves. It has no robot, joint, simulator, viewer, timing or palette position in it, so the same painting can be previewed, planned and painted by any embodiment. The schema is [`pal.schema.json`](pal.schema.json).

## Frame and units

- Millimetres.
- The **canvas frame**: the origin is the top-left corner of the painted surface, x points right, y points down, and the surface is z = 0. Points may lie a little outside the canvas, as a brush may run off an edge.
- Colours are sRGB, written `#rrggbb` in lower case.

## A document

```json
{
  "title": "Squirrel in an autumn tree, morning (after Monet)",
  "canvas": { "width": 600, "height": 450, "ground": "#f2e5c5" },
  "paints": {
    "cerulean/titanium-white:0.65": { "color": "#b4cfdd", "recipe": [{ "pigment": "cerulean", "parts": 0.35 }, { "pigment": "titanium-white", "parts": 0.65 }] }
  },
  "brushes": { "flat-70": { "shape": "flat", "size": 70 } },
  "passes": [
    { "id": "p1", "name": "morning air and distant woods", "strokes": [
      { "id": "p1.1", "type": "fill", "paint": "cerulean/titanium-white:0.65", "brush": "flat-70", "opacity": 0.9,
        "area": { "x": 0, "y": 0, "width": 600, "height": 240 } }
    ] }
  ]
}
```

| Part | Meaning |
|---|---|
| `canvas` | Size in mm, and `ground`: the primed surface's colour before any paint. |
| `paints` | Every paint used, by ID: its `color`, and optionally a `recipe` of pigments in parts. The recipe lets a physical palette be mixed; the colour is what it should look like. |
| `brushes` | Every brush used, by ID: `shape` and `size`, the width of its mark in mm at medium pressure. Shapes: `round`, `flat`, `filbert`, `rigger` (long thin lines), `mop` (soft washes) and `knife` (a painting knife); an optional `bristle`: `soft` (sable, synthetic) or `stiff` (hog). |
| `passes` | In painting order. A pass is one intention: it has an `id`, an optional `name` (what it sets out to do), and its `strokes` in order. An optional `check`: what completing it means, in words ("the trunk's shape, proportions and placement"). A painter takes stock when an intention is complete. An optional `freedom`: how freely its strokes may be realized, `tight` (a highlight in an eye), `some` or `loose` (a broad patch of foliage). The strokes are then where the intention is centred, not exact positions; `tools/realize/` turns them into one painting. Without it, a pass is painted exactly as written. |
| a stroke | `id` (unique; carried through every later stage), `type`, `paint` and `brush` (IDs), `opacity` (0-1, default 1: the coverage the finished mark should achieve, how much it hides what is beneath; not a property of the paint, and how it is achieved, in coats, pressure or paint load, is up to whoever paints it), `technique` (`normal`, `dry` broken and scumbled, or `glaze` a thin veil; default `normal`). How the brush is handled, in a painter's terms: `pressure` (`light`, `medium` or `heavy`; default `medium`), `start` (`touch`: land while already moving, a thin start; or `press`: press down first, a full start; default `touch`) and `end` (`lift` or `taper`: ease off while still moving, a thin end; default `lift`). |
| `type: stroke` | `path`: the line the brush follows, through two or more points; it curves smoothly through three or more. |
| `type: dab` | `at`: one short touch at a point; `angle` (optional): its direction in degrees, 0 along +x, 90 down the canvas; default 0. |
| `type: fill` | `area`: cover a rectangle `{x, y, width, height}`, as a painter lays in a ground or a wash. How it is covered is up to whoever paints it. |

## Checking a document

```sh
docker compose run --rm painting python -m unittest discover -s tools   # checks every committed painting
```

`check-jsonschema` checks the structure. That every stroke's `paint` and `brush` exist is checked by the stage that reads the document.

## Still being shaped

PAL is ours, and not final: fields are added, changed or removed as the painting needs them. It has no version yet.

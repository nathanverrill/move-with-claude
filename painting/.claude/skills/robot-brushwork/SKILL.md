---
# Provenance, kept out of what the model reads: gathered from robot-painting and brush-simulation research (e-David, FRIDA, IMPASTO, robot calligraphy, brush models) and from teachers' lessons (December 2026); paraphrased, sources in the research notes.
name: robot-brushwork
description: The numbers for a robot arm making each kind of brush stroke - press depth past first touch, tilt, lean, speed, touch-down and lift-off ramps, dwell, paint per load, reloading and wiping, and the pitfalls. Use when planning toolpaths, tuning the robot adapter, or reading an execution result. What each stroke is meant to look like, in a painter's terms, is in `brushwork`.
research:
  - docs/research/brushwork-measured.md
  - docs/research/brushwork-written.md
  - docs/research/brushwork-youtube.md
---

# Robot brushwork: strokes in numbers

`brushwork` says what each stroke is and how a painter makes it. This
skill turns that into values an arm can follow. Every value is marked:
**M** where a robot system or measurement used it (source in
`docs/research/brushwork-measured.md`), **E** where it is an estimate
from the sources. Painters' own lessons give almost no numbers; robot
systems give few. Treat E values as starting points to calibrate, not
facts.

## What robot systems control

- **Press depth, not force (M).** Every system found (e-David, FRIDA,
  robot calligraphy) sets how far the tool point goes past the first
  touch, in mm, and calibrates mark width against it per brush. Forces
  are tiny: IMPASTO, on a Franka Panda, added a 0.1 to 4 N wrist force
  sensor, because the arm's own estimate is too coarse. In simulation,
  and on a Panda without a force sensor, control depth.
- **Upright brush (M).** Every system holds the handle perpendicular to
  the canvas. Tilt is used for crisp edges (e-David, with the overshoot
  computed from tilt, press and bristle length) and is otherwise a
  painter's choice not yet tried on robots.
- **Width follows depth, nearly linearly (M).** An ink brush measured
  (Jin 2023), depth past touch → width:

  | Depth (mm) | 2 | 4 | 6 | 8 | 10 | 12 | 14 | 16 | 18 |
  |---|---|---|---|---|---|---|---|---|---|
  | Width (mm) | 3 | 4 | 5 | 6.5 | 10.5 | 12 | 13 | 14 | 14.5 |

  e-David fits a straight line per brush from calibration strokes at
  100 mm/s, landing within 0.02 to 1.32 mm of the target width; its
  finest line is 0.25 mm. Redo the calibration whenever the brush or
  the paint changes.
- **The bristle tip trails the tool (M):** about 0.5 mm per mm of
  press (Karimov). Lead the target by that much, and expect a lift-off
  to lengthen the mark (Zingrebe).

## Every stroke has four phases

1. **Approach.** Travel to about 5 mm above the start (M, FRIDA, at
   slow speed), then move along the normal toward the canvas.
2. **Touch-down.** Never plunge straight to full depth: a vertical
   plunge fans the bristles and leaves a blob (M, Zingrebe, FRIDA).
   Land light (about 0.2 of the depth range, M FRIDA) and ramp to full
   depth while already moving along the stroke.
3. **Stroke.** Hold depth and speed, leading by the lag above. Width and
   colour fade as the brush empties (M); a longer stroke needs a little
   more depth toward its end, or a reload.
4. **Lift-off.** Start rising 1 to 3 mm before the end (M qualitative,
   Zingrebe), ramping to zero depth while still moving. That is the
   painter's taper. Then lift clear, in steps (FRIDA: 10 mm, then
   20 mm, M).

Ramp time is ramp length ÷ speed: 5 mm at 30 mm/s is about 170 ms.

## Values per stroke

Assumes a synthetic round size 6 to 8 (bristle length L about 15 to
20 mm), acrylic, upright canvas. Tilt is from perpendicular; *trail*
means the handle leans back against the travel (pulled).

| Stroke | Press past touch | Force (N) | Tilt | Speed (mm/s) | Touch-down | Lift-off | Per load |
|---|---|---|---|---|---|---|---|
| **Thin or tapered line** | 0.3–1.5 mm (M: 0.25 mm lines; 2 mm gives 3 mm width) | 0.05–0.3 E | 0° M | 20–50 (M: 20–25) | from 5 mm, slowly (M); ramp over 2–5 mm, no dwell E | ramp over 3–5 mm, starting 1–3 mm early E | 150–300 mm E; for precision, every stroke (M) |
| **Wide flat stroke or fill** | round 3–8 mm, flat 1–4 mm E (M: one third of the brush's range, e-David) | 0.5–2 E | 0° M; flat 10–30° trail E | 40–100 (M: 100 in calibration) | from 0.2 of depth (M) over 5–15 mm E | over 5–10 mm E (M: e-David ramps, length not given) | 80–200 mm E (M: FRIDA reloads every 4 strokes) |
| **Dab or stipple** | 0.5–3 mm E | 0.1–1 E | 0° M | straight in at 20–50, slow for the last 5 mm E | dwell 50–200 ms E | straight out 5–10 mm E | 5–15 dabs E |
| **Dry brush or scumble** | 0.5–2 mm E | 0.1–0.5 E | 30–60° trail E | 80–200 E (faster lays less, M qualitative) | land while moving, 5–10 mm E | 5–10 mm E | light load; breaks up within 30–80 mm E |
| **Glaze** | 1–3 mm E | 0.1–0.5 E | 0–20° trail E | 30–80 E | 5–10 mm, no dwell E | 5–10 mm E | 100–300 mm E; wipe the excess (M) |
| **Impasto or loaded** | 0.5–2 mm E | 0.3–1.5 E | 20–45° trail E | 10–30 E (slower lays more, M qualitative) | gentle, over 3–5 mm (M: plunging blobs) | short flick over 2–5 mm E | 20–60 mm E; reload every stroke E |
| **Blend** | 0.5–2 mm E | 0.1–0.5 E | 30–60° trail E | 30–80 E | land while moving, 5–10 mm E | 5–10 mm E | a near-clean brush; light to dark (M) |

**Every stroke:**
- **Depth cap.** Scale the depths by bristle length, and never press
  past about 0.6 L. Beyond that the ferrule nears the canvas and the
  force jumps (brush models); e-David caps depth per brush.
- **Speed and coverage.** At one depth, faster lays less paint and
  slower more (M, ink and watercolour robots). Below about 25 mm/s,
  bristle inertia does not matter (M, Karimov).

## Paint, loading and reloading

- **Dip, then wipe** on the well's edge, every time, so the brush does
  not drip on an upright canvas (M, e-David).
- **Ink load** (M, Jin): dip 1/4 to 1/2 of the brush for 0.5 to 3 s,
  then scrape. Dry brush comes from a light load, not from speed.
- **How often to reload:**
  - Systems: before every stroke for precise work (e-David writing,
    calligraphy), or every 4 strokes (FRIDA default) (M).
  - Teachers: after about 3 strokes (3 to 5).
  - A brush runs dry long before the colour on the canvas does. Track
    mm painted since the dip and reload by length (the table's last
    column), not only on a paint change.
- **Cleaning:** clean only when the colour changes (FRIDA), and paint
  light to dark, so a light brush is not dragged through dark wet paint
  (M).
- **Brush memory:** after a stroke the bristles stay bent, by up to
  5 mm depending on wetness (M). Reshape the tip on the palette, or
  re-dip, before strokes that need a clean point (M: robot calligraphy
  does this every stroke).

## Pitfalls

- **Splay:** pressing straight down, or pressing hard at the start, fans
  the bristles: blobs and doubled edges.
- **Lag and overshoot:** the tip trails, lift-off lengthens the mark,
  and a sharp reversal flips the bristles. Lift slightly before a sharp
  corner, as a painter does.
- **Running dry:** width and colour fade along the stroke; a hollow
  stroke (paint gone) is unusable (M).
- **Upright canvas:** a loaded brush drips and glazes run (wipe after
  dipping); drag pulls bristles down on vertical strokes (E). A wet
  watercolour wash needs the board tilted about 30°.
- **The surface:** canvases and frames flex under the brush (e-David
  replaced a wooden frame with steel). With depths of a few mm, the
  canvas-plane calibration and surface relief matter as much as the
  plan.
- **Checking:** no system senses paint left in the brush. They photograph
  the canvas (in diffuse light: wet paint glares) and repaint until close
  enough.

## Where our stack stands

What `tools/planner/plan.py` and `tools/robot-panda/run.py` do now,
against the values above:

- **Touch-down:**
  - Now: the planner comes down at travel speed to 5 mm above the surface,
    then at 20 mm/s. With the spring brush, this cut force peaks from 4.1
    to 0.3 N and the mean error from 2.4 to 1.3 mm.
  - Still to try: ramping in while already moving along the stroke.
- **Press depth:**
  - Now: none. The toolpath's canvas z is height above the surface,
    and paint segments are z = 0, "touching" within 1 mm.
  - Pressing in means z < 0, scaled by the brush. The schema already
    allows it; `TOOLPATH.md` must say what it means before the planner
    uses it.
- **Speed:**
  - Now: 150 mm/s for every stroke.
  - The values say: 20–50 mm/s for lines, up to 100 for fills, and
    10–30 for loaded strokes.
- **Tilt:** the brush is near perpendicular, with its roll free.
  Trailing tilt for dry brush, blends and impasto needs orientation in
  the toolpath, which it doesn't carry yet.
- **Reloading:**
  - Now: only when the paint or brush changes.
  - The values say: also by length painted since the dip, with a wipe.
- **Contact:**
  - Now: collisions are off by default, so the simulation cannot show
    splay, drag or paint running out.
  - An experiment, `run.py --spring 20`, makes the bristles a spring
    20 times stiffer than real with friction 20 times lower, so the
    bend and drag match a real brush. It keeps contact 97% of the time
    at a 1.7 mm median bend and 0.17 N as a real brush would feel it.
    Results are in `docs/architecture.md`.
  - Until it can, these values shape the plan, and the execution
    result checks only position.

Change these one at a time, measured on the squirrel baseline, and say
which value moved and why.

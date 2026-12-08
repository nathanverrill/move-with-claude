# Brushwork: measured numbers

What robot-painting, robot-calligraphy and brush-simulation work has actually measured or used for one brush on a canvas, and the working ranges that follow for each kind of stroke. Gathered December 2026 for the Panda in MuJoCo now and a real arm later.

**How to read it.** Every number is marked **M** (measured or used in a cited system; source in brackets) or **E** (an estimate drawn from the sources, not measured by anyone). Most robot systems control *press depth* (how far the tool point goes past first touch, in mm), not force. Press depth is what this project should control too, and what MuJoCo can simulate. Only one system (IMPASTO) closes a force loop, and it needed an external wrist force sensor to do it.

**The short version.**
- Press depth past first touch is the control knob everywhere. Width rises roughly linearly with it, then saturates once the belly is down: about 0.6-0.8 mm of width per mm of press for a soft ink brush [Jin 2023]. e-David fits a straight line per brush [Gülzow 2018].
- Every working system holds the brush **perpendicular** to the canvas. Tilt is named as future work [Zingrebe 2023] or used only for special edge work [Gülzow 2022].
- Speeds used are slow: 20-25 mm/s for calligraphy and brush-model work [Electronics 2025; Karimov 2024] and 100 mm/s for e-David calibration [Gülzow 2018]. Slower strokes lay more paint per mm [Busker 2019].
- Start strokes light and press in as the brush moves. Pressing straight down fans the bristles unpredictably [FRIDA] and leaves blobs [Zingrebe 2023]. Lift-off makes strokes longer than planned [Zingrebe 2023].
- Reloading: before every stroke [Zingrebe 2023; Wang 2020; IMPASTO], every 4 strokes [FRIDA code default], or variable [e-David]. Nobody measured mm of stroke per load. Width and darkness fall along a stroke [Busker 2019; Strassmann 1986].
- Every serious system checks results with a camera and repaints [e-David, FRIDA, IMPASTO].

---

## 1. Sources and what each measured

### Robot painting

**e-David, Univ. Konstanz: Gülzow, Grayver & Deussen 2018, "Self-Improving Robotic Brushstroke Replication" (Arts 7(4):84)**
- Robots: Reis RV-20 6 and ABB IRB 1200. Paints: acrylic and gouache. Brushes: DaVinci Junior 8 and 12 (12 mm bristles in the reproduction example). The canvas sits on a steel frame, angled to keep the arm out of singularities.
- "Pressure" means the depth of the tool point (set at the brush tip) past the canvas plane, in mm (Z = 0 is the canvas surface). It is not a force.
- Calibration **M**: the brush starts 5 mm off the canvas, held perpendicular. It moves in a straight line at 100 mm/s while the distance drops at a known rate, giving one stroke that widens as it goes. A camera measures width per column. A linear width(Z) model is fitted per brush, and each brush has its own maximum Z so it does not break.
- Results **M**: chosen widths hit within 0.02-1.32 mm, depending on the brush. Lines as fine as 0.25 mm are possible. The largest linear-model error was 0.5 mm, on the largest brush. The Junior 12 is good near 10 mm widths, the Junior 8 near 5 mm. Every brush must be calibrated individually, because commercial brushes vary.
- Strokes up to about 100 mm long reproduce reliably to within a few mm. A preprogrammed pressure ramp is used at the start and end of a stroke, and width is held constant in the body (ramp length not given).
- Paint: 30 mL steel cups last about one overnight session. The brush is wiped on the cup edge after dipping so it does not drip. A water jet washes it before each new colour. No sensor watches paint level. A "hollow" stroke, where the brush ran out of paint, is unusable as a reference. Reload frequency was varied between artworks; with wet paint on the canvas, the brush scraped paint off and made surface effects.
- Pitfalls: brushes deform, so the tip position drifts after strokes; wet paper warps; a wooden frame moved too much (steel is used now) and people leaning on it changed results. Brush angle and twist were never optimised.

**e-David: Zingrebe, Gülzow & Deussen 2023, "Robotic Writing of Arbitrary Unicode Characters Using Paintbrushes" (Robotics 12(3):72)**
- Same robots and the same "pressure = mm of the tool point behind the canvas" convention. The brush is held vertically.
- Calibration **M**: semicircles at a grid of pressures and radii (e.g. a 15 mm radius at 2.5 mm pressure), photographed and skeletonised, give regressions for the pressure needed for a target width and for the *brush lag*: the tip trails the tool point by an amount that depends on pressure and curvature. The plots span roughly 0-12.5 mm pressure and 2-10 mm widths (read from the axes). Measured widths in the test glyphs ran about 4.4-11.4 mm.
- Even a constant lag offset visibly improves strokes. One example writes at a constant 2 mm pressure.
- **M** practice: the brush is dipped before *every* stroke, then wiped off the canvas so it does not lay too much paint. Pressure is *limited at the start of each stroke* rather than lowering straight down, to avoid blobs.
- Pitfalls: width changes along a stroke even at constant pressure. On lift-off, friction drops and the bristles spring forward, so the mark comes out *longer* than planned. The authors name lead angle and lift-off lengthening as parameters still to calibrate.

**e-David: Gülzow, Paetzold & Deussen 2022, "Region-Based Approaches in Robotic Painting" (Arts 11(4):77)**
- Practice **M**: for area filling, the press is set one third of the way between the brush's minimum and maximum pressure, which gives a known width. Fill regions are about 5 widths across for round brushes.
- To paint a crisp edge, the brush is tilted sideways. The tip then swings on an arc of radius equal to the bristle length about the ferrule, so the overshoot follows from tilt angle (degrees from the canvas normal), press (mm) and bristle length (mm).
- Accuracy **M**: ±0.2 mm with camera feedback, ±0.5 mm from the formula alone. The feedback camera resolves 0.3 mm per pixel.
- "Gestural" regions (zig-zag scribble, **dabbing**, swirl) are painted, then checked with the camera and repainted until covered. Drying times have to be planned for.

**e-David: Lindemeier, Spicker & Deussen 2015, "Hardware-Based Non-Photorealistic Rendering" (CGF)**
- Reis RV20-6 with acrylic, on 50 × 70 cm board. The six axes let it vary the angle of attack.
- It paints back to front, large brush first, then smaller brushes.
- A Canon 5D camera checks the canvas after strokes. Strokes continue until the canvas is close enough to the target; with opaque acrylic, colours are dithered with oriented strokes.

**FRIDA, CMU: Schaldenbrand, McCann & Oh 2022 (arXiv 2210.00664) and the `cmubig/Frida` code**
- Rethink Sawyer, premixed acrylic, 11 × 14 in canvas board. The brush is rigidly mounted and always perpendicular to the canvas.
- An operator sets the lightest and the hardest touch. Stroke "height" is a normalised 0-1 value between them, so there is no mm in the paper.
- **M**: stroke start and end points are fixed at a light 0.2 of that range, because when the brush first presses down the bristles fan out unpredictably. Starting light lets them trail consistently behind the path.
- Code **M**: approach 20 mm above the canvas, then 5 mm above at a slow speed, then press. Lift-off rises 10 mm, then 20 mm, over the last points. Paint is fetched every 4 strokes by default (`how_often_to_get_paint=4`) and on every colour change. Fetching is three small jittered dabs in the paint well.
- **M**: the brush is cleaned (water, then 5 rubs on a rag) only when switching colours. Strokes go light to dark, so the brush cannot drag wet dark paint into light areas.
- Diffuse lighting is needed, because wet paint glares into the camera.

**Spline-FRIDA: Chen, Schaldenbrand et al. 2024 (arXiv 2412.00597)**
- OptiTrack motion capture of people drawing, with 20-200 strokes per drawing, resampled to 32 points.
- **M (negative result)**: the mocap could not measure the tip's height precisely enough, and small height changes alter thickness drastically. So height is optimised separately, not learned from people.

**IMPASTO: Wang, Li, ... Zhang 2026 (arXiv 2603.29315)**
- **Franka Emika Panda**, with an external 6-axis force/torque sensor at the tip that measures **0.1-4 N**. Using it reduces dependence on the robot's own force estimate.
- Oil paint, a round synthetic Zen Series 43 size 8 brush trimmed to 5 cm, held perpendicular. The 18 × 21 in board lies flat under a top-down RealSense D435.
- Control **M**: at stroke start, an admittance loop ramps the normal force up to the target with a smoothed error. Once the target is reached, it switches to impedance control and holds that height for the rest of the stroke.
- Force sets both thickness and width, through a calibration curve r(F) = r_min + k·F^γ. The stroke force is a normalised 0-1 parameter.
- A motorised water spinner cleans the brush between strokes. 24 premixed colours sit in trays.

**Busker robot: Scalera, Seriani, Gasparetto & Gallina 2019 (J. Intell. Robot. Syst. 95:871)**
- UR10, watercolour, Raphaël Soft Aqua brushes (high fluid retention), with four brushes on magnetic quick-change mounts. The drawing plane is calibrated for flatness first.
- **M** (qualitative): colour intensity and width both *decrease along a stroke* as the brush empties. Both rise slightly at the end, where the trapezoidal speed profile slows down: slower brushing lays more paint per mm.

**Karimov et al. 2024, "Physically Motivated Model of a Painting Brush for Robotic Painting and Calligraphy" (Robotics 13(6):94)**
- Jaka Zu 3 cobot. Brushes: a synthetic round "Malevich 6", and a synthetic liner "Gamma" No. 1 (1-2 mm footprint, 20 mm bristles). Paint loaded by dipping the brush 7 mm deep.
- Footprints are photographed through matte acrylic from behind; the paper compares this with test strokes and side-view photos.
- Fits **M**:
  - Footprint width against height is a cubic, w(z) = max(0, 0.024z³ − 0.42z² + 2.75z − 2.35) mm (RMSE 0.51 mm). It rises steeply over the first few mm, then flattens near 4-5 mm. The height convention is as defined in the paper; recheck before reuse.
  - The tip-to-force-centre distance grows about 0.46-0.52 mm per mm of press.
- 25 mm/s is treated as slow enough that bristle inertia does not matter.
- Pitfalls **M**:
  - The bristles keep their bend after a stroke (hysteresis), and how much depends on wetness. In repeat tests the tip drifted up to 5 mm (usually about 0).
  - The liner needs low-curvature paths.
  - Errors come from canvas relief, TCP height calibration, paint left in the brush, and dipping deeper than during calibration.

**Jia & Manocha 2023, "Sim-to-Real Brush Manipulation" (arXiv 2309.08457)**
- UltraArm (3-DoF) with a RealSense D415, painting watercolour-style.
- Stroke thickness can only be changed through contact force. Precise force sensors are often unavailable, so force is inferred from images.
- The arm cannot tilt the brush.

### Robot calligraphy and ink

**Jin et al. 2023, "A Semi-automatic Oriental Ink Painting Framework for Robotic Drawing from 3D Models" (IEEE RA-L, arXiv 2308.11187)**
- **M**: descent past the height where the tip just touches (mm) against widest stroke width (mm):

| descent (mm) | 2 | 4 | 6 | 8 | 10 | 12 | 14 | 16 | 18 |
|---|---|---|---|---|---|---|---|---|---|
| width (mm) | 3 | 4 | 5 | 6.5 | 10.5 | 12 | 13 | 14 | 14.5 |

- Fit: descent = 1.178·width − 0.801 (R² 0.957). The footprint is droplet-shaped; deeper descent bends the brush more and widens the stroke.
- Ink load **M**: set by the fraction of the brush dipped (1/4 to 1/2) and the dip time (0.5-3.0 s). The brush is soaked in light ink and scraped on the stone edge in 4 directions before a dip in dark ink. Drawing speed was fixed.
- Dry brush (*kasure*) comes from too little, uneven ink. They model it as proportional to stroke area and control it by ink quantity, not speed.

**Wang, Chen, Deng, Hutchinson & Dellaert 2020, "Robot Calligraphy using Pseudospectral Optimal Control..." (arXiv 1911.08002)**
- Franka arm. The brush mark has a width, a drag (tail) and an offset of the mark from the handle; all three were measured from real footprints at a range of heights.
- **M**: width and drag rise almost linearly with press. The offset peaks partway, and the tip drifts opposite to the direction of motion. Width and drag settle gradually, modelled with an inertia constant of 0.02.
- **M**: the robot re-inks after *every* stroke, because the tip gets messy. To reshape it, the brush is pressed down hard on the ink stone to flatten the tip, then drawn to the edge in several directions with shrinking extent. Slow end-effector speed avoids jerk and vibration.

**Brush stroke-based trajectory model for robotic Chinese calligraphy, Electronics 14(15):3000, 2025**
- Aubo-i5 with brushes of 48 mm × 6 mm radius and 32 mm × 4.5 mm radius.
- Writing speeds **M** over 100 trials per stroke type: horizontal 21.3-22.9 mm/s, vertical 19.8-20.3, short left-falling 19.5-20.2, long left-falling 20.2-21.7, right-falling 21.0-22.7.
- Strokes follow the classic three stages: entry (*qibi*), travel (*xingbi*) and exit (*shoubi*, hidden-tip or exposed-tip). Width depends on press height and tilt, given only as formulas.

### Brush simulation

**Strassmann 1986, "Hairy Brushes" (SIGGRAPH)**
- A stroke is a path of positions plus pressure. Each bristle carries a finite ink supply that runs down along the stroke.
- More pressure spreads the bristles and puts more of them in contact. This is the root of later "ink runs out along the stroke" models; Jin 2023 cites it.

**Baxter et al. 2001, "DAB: Interactive Haptic Painting with 3D Virtual Brushes" (SIGGRAPH)**
- Brush force grows piecewise-linearly with penetration: a soft spring until the penetration equals the brush-head length, then a much stiffer one, because the ferrule is now on the canvas. Friction acts against the brush velocity.
- Force runs at about 1 kHz and deformation at about 30 Hz.
- Stiff oil/acrylic brushes are modelled as spring trusses (round, flat, filbert); soft calligraphy (*fude*) brushes as a chain.
- Lesson for MuJoCo: model the bristle as a soft spring, with a hard stop at the ferrule.

**Chu & Tai (Moxi, 2005) and Chen et al. ("Detail-preserving paint modeling for 3D brushes", 2010)** are simulation methods for ink flow and paint transfer. Their papers' parameters are simulation units, not physical measurements, so they are not used for numbers here.

### People

- **CalliSense, 2025 (arXiv 2502.15883).** An IMU on the brush and finger-pressure sensors were used with a calligraphy teacher and students. No physical units are reported. The students wrote about **3× slower** than the teacher. The teacher tilts the brush *against* the writing direction to add strength, and the biggest pressure difference from students came about 2/5 of the way through a stroke.
- **J-STAGE J. Biomech. Sports Exerc. 24 (2020).** Motion capture of an expert, an intermediate and a novice calligrapher. Absolute writing speeds did not differ significantly, but the expert changed velocity more smoothly, with less vertical brush movement. Only the abstract was read.
- **No study was found** that measured a painter's or calligrapher's brush force in newtons, or painters' stroke speeds in mm/s. One patent notes that a brush gives the hand almost no force feedback, which fits the force being tiny.

---

## 2. Recommended working ranges by stroke type

Brush assumed: synthetic round about size 6-8 (bristles L ≈ 15-20 mm) or a flat of similar size, acrylic. Panda brush on an upright canvas. Press depth is measured from first touch along the canvas normal. Where a source used a different brush, the value is scaled by bristle length. Tilt is degrees from the canvas normal: 0° = perpendicular. "Trail" means the handle leans back against the travel direction, so the tip is dragged ("pull"). "Lead" means it leans forward, pushing the bristles.

| Stroke | Press past contact | Force (N) | Handle tilt | Speed along canvas | Touch-down ramp | Lift-off ramp | Stroke length per load |
|---|---|---|---|---|---|---|---|
| **Thin line** (tip only) | 0.3-1.5 mm (≈ 0.02-0.08 L). **M**: e-David lines to 0.25 mm wide at small Z [Gülzow 2018]; descent 2 mm gives a 3 mm width for an ink brush [Jin 2023] | 0.05-0.3 **E** (below what the Panda's own estimate can resolve) | 0° **M** [all systems]; or 10-20° trail **E** for a steadier tip | 20-50 mm/s. **M**: 20-23 mm/s [Electronics 2025], 25 mm/s [Karimov 2024] | Approach from 5 mm at slow speed **M** [FRIDA]; press over 2-5 mm of travel, no dwell **E** | Start rising 1-3 mm before the end, because lift-off lengthens marks **M**-qualitative [Zingrebe 2023]; rise over 3-5 mm **E** | 150-300 mm **E** (little paint used). Re-ink every stroke for precise work **M** [Zingrebe 2023; Wang 2020] |
| **Wide flat stroke** (belly down, or a flat brush) | 3-8 mm round (≈ 0.25-0.5 L); 1-4 mm flat **E**. **M**: e-David fills at 1/3 of the brush's pressure range [Gülzow 2022]; 8-12 mm descent gives 6.5-12 mm width on a long ink brush [Jin 2023] | 0.5-2 **E**. IMPASTO sensor range 0.1-4 N **M** | 0° **M**; flat brush 10-30° trail **E** | 40-100 mm/s. **M**: 100 mm/s for e-David calibration strokes [Gülzow 2018] | Ramp from light (≈ 0.2 of range **M** [FRIDA]) to full over 5-15 mm (≈ 1 brush width) **E**; force-ramped start **M** [IMPASTO] | Ramp out over 5-10 mm **E**; e-David uses a fixed end ramp **M** (length not given) | 80-200 mm **E**. Width and darkness fall along the stroke **M** [Busker 2019]; FRIDA reloads every 4 strokes **M** |
| **Dab / stipple** | 0.5-3 mm **E**. For a broken dab, just reach contact | 0.1-1 **E** | 0° **M** [FRIDA paint-well dabs; e-David dabbing]; more tilt gives longer contact and denser dots (UR3 stipple demo, qualitative) | Approach normal to the canvas at 20-50 mm/s, slow for the last 5 mm **E** (FRIDA slows for its last 5 mm **M**) | Dwell 50-200 ms at depth **E**. Dip time in ink was 0.5-3 s [Jin 2023], which is too long for a dab | Straight back out 5-10 mm, no sideways motion **E** | 5-15 dabs per load **E**; e-David checks dab coverage with the camera and re-dabs **M** [Gülzow 2022] |
| **Dry brush** | 0.5-2 mm, light, so only high spots catch **E** | 0.1-0.5 **E** | 30-60° trail, belly skimming **E** | 80-200 mm/s; fast lays less paint per mm **M**-qualitative [Busker 2019] | Touch down while already moving (a "landing"), 5-10 mm ramp **E** | Lift while moving, 5-10 mm **E** | Load lightly, then blot or scrape. Broken marks within 30-80 mm by design **E**. **M**: dry brush comes from too little, uneven ink, and is controlled by load, not speed [Jin 2023] |
| **Glaze** (thin, fluid, transparent) | 1-3 mm **E** | 0.1-0.5 **E** | 0-20° trail **E** | 30-80 mm/s **E** | 5-10 mm ramp **E**; avoid any dwell (puddles) **E** | 5-10 mm **E** | 100-300 mm **E**. Fluid load on an upright canvas runs: wipe off excess **M** [e-David cup edge; Zingrebe off-canvas wipe] |
| **Impasto / loaded** | 0.5-2 mm: lay paint, do not scrub **E** | 0.3-1.5 **E** | 20-45° trail, so the paint rolls off the belly **E** | 10-30 mm/s; slower deposits more paint per mm **M**-qualitative [Busker 2019] | Touch down gently over 3-5 mm **E**; a vertical press leaves blobs **M** [Zingrebe 2023] | Lift with a short flick over 2-5 mm **E** | 20-60 mm **E**. Reload every stroke **E** (IMPASTO cleans and reloads per stroke **M**) |
| **Blend** (soft edge, wet into wet) | 0.5-2 mm **E** | 0.1-0.5 **E** | 30-60° trail **E** | 30-80 mm/s, many short passes **E** | Touch down while moving, 5-10 mm **E** | 5-10 mm **E** | Run on a nearly clean brush; wipe often. Order light to dark **M** [FRIDA] so the brush does not drag dark paint into light areas |

Scale rule (**E**): for another brush, scale press depths by bristle length L. Never exceed about 0.6 L: past that the ferrule nears the canvas, force climbs sharply **M** [DAB force model], and the brush can be damaged **M** [e-David per-brush max Z].

Time conversion (**E**): ramp time = ramp length ÷ speed. A 5 mm ramp at 30 mm/s takes about 170 ms.

Lag (**M**): the mark trails the tool point by roughly 0.5 mm per mm of press [Karimov 2024]. Lead the target by that much, or calibrate as e-David does [Zingrebe 2023].

---

## 3. How these systems check the result

- **Camera after strokes, then repaint** (e-David, FRIDA, IMPASTO, cloudPainter). e-David compares canvas and target in CIELAB, places strokes until the difference is small, and reaches ±0.2 mm on edges at 0.3 mm/px [Gülzow 2022]. IMPASTO plans each stroke with a model-predictive controller and closes the loop with a top-down camera. Diffuse lighting avoids glare from wet paint [FRIDA].
- **Calibration strokes per brush**: a press-depth ramp stroke [Gülzow 2018], semicircle grids for lag [Zingrebe 2023], footprints photographed through glass [Karimov 2024], a descent ladder [Jin 2023], or an operator setting the lightest and hardest touch [FRIDA]. They must be redone when the brush or paint changes.
- **Reload rules**: before every stroke [Zingrebe 2023; Wang 2020 (which also reshapes the tip)]; every 4 strokes plus each colour change [FRIDA]; between strokes with cleaning [IMPASTO]; variable [e-David]. Always wipe on the cup edge or off-canvas after dipping. No system senses the paint left in the brush. A "hollow" stroke is caught only by the camera.

## 4. Known pitfalls

- **Bristle splay on touch-down.** A vertical plunge fans the bristles unpredictably [FRIDA] and leaves blobs [Zingrebe 2023]. Start light, already moving.
- **Lag and overshoot.** The tip trails the tool by about 0.5 mm per mm of press [Karimov 2024]. Lift-off lets the bristles spring forward and lengthens the stroke [Zingrebe 2023]. Corners and direction reversals disturb the deflection [Gülzow 2022].
- **Hysteresis / brush memory.** Bristles stay bent after a stroke, depending on wetness; repeat tests drifted up to 5 mm [Karimov 2024]. The tool point shifts as the brush deforms [Gülzow 2018]. Fix: reshape on the palette or reload each stroke [Wang 2020].
- **Paint running out.** Width and darkness fall along the stroke [Busker 2019; Strassmann 1986]. Width also changes at constant press [Zingrebe 2023]. Hollow strokes are unusable as references [Gülzow 2018].
- **Upright canvas.** A loaded brush drips: wipe after dipping [Gülzow 2018]. Fluid glazes run (**E**). A stretched canvas flexes and a frame moves under press: e-David had to replace wood with steel, and people leaning on the frame changed results [Gülzow 2018]. Drag on the canvas pulls the brush down the canvas on vertical strokes (**E**).
- **Calibration of the canvas plane.** Press depths are only a few mm, so canvas relief and TCP height error matter as much as the plan [Karimov 2024]. Calibrate the surface first [Busker 2019].
- **Force is tiny.** Useful brush forces are well under a few newtons, too small for a robot's built-in force estimate. IMPASTO added a dedicated wrist force sensor. For the simulated Panda, control press depth, not force (**E**).
- **Wet paint pick-up.** A light brush through dark wet paint smears it: paint light to dark [FRIDA]. Scraping wet paint off the canvas makes unplanned textures [Gülzow 2018].

---

## Sources

- Gülzow, Grayver, Deussen (2018). Self-Improving Robotic Brushstroke Replication. *Arts* 7(4):84. https://www.mdpi.com/2076-0752/7/4/84
- Zingrebe, Gülzow, Deussen (2023). Robotic Writing of Arbitrary Unicode Characters Using Paintbrushes. *Robotics* 12(3):72. https://www.mdpi.com/2218-6581/12/3/72 (PDF: https://graphics.uni-konstanz.de/publikationen/Zingrebe2023RoboticWriting/paper.pdf)
- Gülzow, Paetzold, Deussen (2022). Region-Based Approaches in Robotic Painting. *Arts* 11(4):77. https://www.mdpi.com/2076-0752/11/4/77
- Lindemeier, Spicker, Deussen (2015). Hardware-Based Non-Photorealistic Rendering Using a Painting Robot. *Computer Graphics Forum*. https://graphics.uni-konstanz.de/publikationen/Lindemeier2015HardwareBasedNon/Lindemeier2015HardwareBasedNon.pdf
- Schaldenbrand, McCann, Oh (2022). FRIDA: A Collaborative Robot Painter with a Differentiable, Real2Sim2Real Planning Environment. https://arxiv.org/abs/2210.00664; code https://github.com/cmubig/Frida (`src/brush_stroke.py`, `src/painter.py`, `src/options.py`)
- Chen, Schaldenbrand et al. (2024). Spline-FRIDA. https://arxiv.org/abs/2412.00597
- Wang, Li, Zhu, Yu, Goldberg, Fei-Fei, Wu, Li, Zhang (2026). IMPASTO: Integrating Model-Based Planning with Learned Dynamics Models for Robotic Oil Painting Reproduction. https://arxiv.org/abs/2603.29315
- Scalera, Seriani, Gasparetto, Gallina (2019). Busker Robot: A Robotic Painting System for Rendering Images into Watercolour Artworks. *J. Intell. Robot. Syst.* 95:871. https://doi.org/10.1007/s10846-018-0937-y (post-print: https://arts.units.it/retrieve/e2913fdd-3d2d-f688-e053-3705fe0a67e0/paper_robot_MEDER.pdf)
- Karimov et al. (2024). Physically Motivated Model of a Painting Brush for Robotic Painting and Calligraphy. *Robotics* 13(6):94. https://www.mdpi.com/2218-6581/13/6/94
- Jia, Manocha (2023). Sim-to-Real Brush Manipulation using Behavior Cloning and Reinforcement Learning. https://arxiv.org/abs/2309.08457
- Jin et al. (2023). A Semi-automatic Oriental Ink Painting Framework for Robotic Drawing from 3D Models. *IEEE RA-L*. https://arxiv.org/abs/2308.11187
- Wang, Chen, Deng, Hutchinson, Dellaert (2020). Robot Calligraphy using Pseudospectral Optimal Control in Conjunction with a Novel Dynamic Brush Model. https://arxiv.org/abs/1911.08002
- Brush Stroke-Based Writing Trajectory Control Model for Robotic Chinese Calligraphy (2025). *Electronics* 14(15):3000. https://doi.org/10.3390/electronics14153000
- Strassmann (1986). Hairy Brushes. *SIGGRAPH* 20(4):225. https://doi.org/10.1145/15886.15911; thesis https://dspace.mit.edu/handle/1721.1/78948
- Baxter, Scheib, Lin, Manocha (2001). DAB: Interactive Haptic Painting with 3D Virtual Brushes. *SIGGRAPH*. https://doi.org/10.1145/383259.383313
- CalliSense (2025). An Interactive Educational Tool for Process-based Learning in Chinese Calligraphy. https://arxiv.org/abs/2502.15883
- Expert/intermediate/novice calligraphy motion capture (2020). *Japanese J. Biomechanics in Sports and Exercise* 24:1-7. https://www.jstage.jst.go.jp/article/jjbse/24/0/24_2020_001/_article/-char/en (abstract only)
- Bidgoli et al. (2020). Artistic Style in Robotic Painting: a Machine Learning Approach to Learning Brushstroke from Human Artists. https://arxiv.org/abs/2007.03647 (mocap brush rig, no physical stroke numbers)
- cloudPainter, Pindar Van Arman: feedback-loop painting, no published brush parameters. https://en.wikipedia.org/wiki/Pindar_Van_Arman

Not reached or not usable: the HKU 2006 IROS brush-footprint study (depths −1 to −6 mm at several speeds, per its abstract; the host did not resolve); Strassmann's thesis full text (403); the Karimov 2024 dry-brush paper in Russian (404).

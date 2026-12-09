---
# Provenance, kept out of what the model reads: distilled from the transcripts of 5 YouTube videos by Aaed Musa and James Bruton (December 2026); paraphrased, sources in the research notes.
name: actuators-and-mechanisms
description: Choosing, designing, building and testing robot joints - quasi-direct-drive brushless actuators with ODrive-style FOC controllers, cycloidal, planetary and capstan reducers, belts and gearmotors, hobby servos, series-elastic force sensing, backlash, torque and speed, heat, 3D-printed versus machined parts, leg and arm mechanisms - and how to carry those facts into a MuJoCo model (gear ratio, armature, friction, force and joint limits). Use when picking or sizing an actuator, designing a gearbox or leg linkage, debugging a joint that is weak, hot, sloppy, noisy or drifting, planning a joint test bench, adding compliance or force control, or turning a real robot's drivetrain into simulator parameters.
research:
  - research/hardware.md
---

# Actuators and mechanisms

A robot joint is a motor, a speed reducer and a controller. Choose them together, design the whole joint before building any one part, and test the built joint against its own numbers before trusting any datasheet. The same facts set the parameters of the joint in simulation.

## 1. Pick the actuator type from the job

| Job | Choose | Why |
|---|---|---|
| Dynamic legs (trot, jump, absorb landings) | Quasi-direct drive (QDD): high-torque brushless outrunner + reduction of about 3:1 to 10:1 + FOC controller | Fast, efficient, backdrivable; compliance set in software |
| Dynamic legs on a tight budget | Brushless motor + capstan (rope) drive, about 10:1 | Zero backlash, very transparent, cheap |
| Compact QDD | Reducer inside the stator bore (planetary or cycloidal) | Saves length; costs custom parts |
| Precise, slow, gravity-loaded joint | Gearmotor with high ratio (tens to one), encoder on the motor | Holds position cheaply; not backdrivable, not compliant |
| Force-controlled arm | Series-elastic joint: spring between drive and output, measure both sides | Measures and commands force with stiff, cheap drives |
| Small walkers, grippers, prototypes | Hobby or serial servos | Cheap and simple; weak, position-only, limited feedback |
| Pushing large loads, no budget for valves | Avoid pneumatics | Cylinders are strong but valves and compressor dominate cost |

Rules of thumb:
- A weak motor needs a high ratio (the hobby servo); a strong, wide motor needs only a small one. Torque density rises with the air-gap radius, so prefer flat, wide ("pancake") outrunners for QDD.
- Keep QDD ratios under about 10:1, or the joint stops being backdrivable and compliant.
- Actuators drive both cost and capability; budget them first.
- Choose a layout that keeps gravity off the joints you want to force-control: a SCARA arm (all axes vertical, a linear axis for height) needs the same force to move up or down.

## 2. Motors

- Brushless motor basics: slots (coils) are a multiple of 3, poles (magnets) a multiple of 2. Common QDD layouts here: 36 slots with 40 or 42 poles.
- A steel back-iron ring on the rotor concentrates flux: more torque per amp, better efficiency. A printed rotor is fine to prove a concept, not for the final joint. Keep the air gap small (about 1.2 mm in a hand-built 100 mm stator).
- Stator laminations exist to stop eddy-current heating; never replace them with solid steel.
- Cheap drone motors are wound for speed. Rewinding with as much copper as fits can roughly triple torque; use several thin parallel strands rather than one thick wire, and an online winding calculator for the pattern.
- Before winding, design the whole actuator: check that end-turns leave the bore clear if a reducer goes inside.
- Measure Kv yourself: drive the motor as a generator at a known speed with another motor and read RMS phase voltage. One rated 90 Kv measured 108.
- Smoke-test a hand-built motor with a hobby ESC and a knob before assembling the joint.
- Clamp anything that spins fast; a loose rotor's inertia can short and destroy the electronics.

## 3. Reducers and backlash

| Reducer | Strengths | Watch for |
|---|---|---|
| Planetary | Strong, quiet with helical-type teeth, easy to service | Tooth clearance must be tuned in test prints; some backlash |
| Cycloidal | Near-zero backlash in theory; any ratio in about the same space | Eccentric disc vibrates unless a second disc runs 180 degrees out of phase; tight tolerance stack; real backlash larger than theory |
| Capstan | Zero backlash, transparent, cheap | Needs zero-stretch rope (Dyneema-type) and secure anchors |
| Belt (T5 etc.) | Flexible layout, quiet | Stretch adds compliance |
| Extra spur stage | Lets a fast motor drive a slow joint | Adds backlash |
| Lead screw | Linear motion | Cheap threaded rod jams and nuts loosen; use real lead or ball screws |

- Cycloidal geometry: ratio equals the disc's lobe count; N+1 pins and N lobes give N:1 (9 pins, 8 lobes give 8:1). Draw the epicycloid with equation-driven curves in CAD.
- Backlash comes from tolerances and loose couplings as much as from the reducer type. A loose link between geared motor and joint makes a robot slow and sloppy however strong the motor.
- Plan encoder placement when you choose the motor; a gearmotor with nowhere to mount an encoder is hard to control.

## 4. Controllers, sensing, homing

- Use an FOC controller (ODrive S1 or similar), not a hobby ESC: ESCs give neither torque nor position control. FOC gives position, velocity and torque modes.
- Mount a diametric magnet on the rotor end over the controller's onboard encoder.
- Set compliance with gains: low gains backdrive easily; high gains feel like a stiff spring; full torque is nearly rigid. This virtual spring is what absorbs landing shocks.
- Cheap clone controllers can cost more time in firmware than they save in money; budget for it or buy known boards.
- Without absolute encoders, home at startup: drive each joint slowly to its hard stop and detect the stop by a rise in current; home all legs together.
- Slow serial buses and 8-bit arithmetic cause lag and imprecise kinematics; use a 32-bit microcontroller (Teensy class) or a fast bus.

## 5. Force control and compliance

Two routes; pick one per joint:

1. **Mechanical spring (series elastic).** Drive an outer hub; connect it to the output through springs that preload both directions equally; measure drive angle and output angle; force = spring rate x difference. Then command force, not position: the joint yields when pushed unless the commanded force rises. Leave space to add springs and tune stiffness.
2. **Transparent drive (QDD or capstan).** Estimate torque from motor current and shape stiffness and damping in the controller. No extra parts, but needs low friction and low ratio.

Add passive compliance where impacts happen: a squash-ball foot gives grip and give; a hard TPU foot shredded on rough floors.

## 6. Test a joint before building the robot

Build one joint, then one leg, then the robot. For each new joint:

- [ ] Spin test: top speed at the supply voltage (a 9:1 QDD reached about 140 rpm; an 8:1 one about 209 rpm at 22 V).
- [ ] Position toggle: move between two set points; watch overshoot and noise.
- [ ] Compliance sweep: backdrive by hand at low, medium and full gains.
- [ ] Load hold: hang known weights on a known lever; note when it can no longer lift, and when it heats.
- [ ] Peak torque: press the arm onto a scale through a known lever; torque = force x lever. The hobby builds here reached about 12 to 16 Nm.
- [ ] Thermal: feel or measure coil and housing temperature during holds. Static holding is the worst case.
- [ ] Backlash: wiggle the output with the motor locked; compare to the reducer's theory.
- [ ] Lifetime: cycle one joint for hours or days when the parts are cheap or unknown.
- [ ] Lubrication: grease the reducer before testing; dry gears wear and heat.

Failure signs and causes:

| Symptom | Likely cause | Fix |
|---|---|---|
| Grinding noise after a load test | Coil heat softened a printed housing; rotor off centre | Metal near the stator, cooling vents, lubricant, lower sustained current |
| Far more backlash than expected | Tolerance stack in pins, bearings, spacers | Tighten tolerances, machine the fixed ring |
| Joint weak despite big motor | Loose coupling or wrong winding | Stiffen the coupling; measure Kv and phase resistance |
| Robot veers one way whatever the software does | Mechanical asymmetry (identical rather than mirrored legs) | Mirror left/right and front/back parts; test twist stiffness both ways |
| Controller faults, erratic motion | Cheap firmware, bad config | Swap firmware or board; test on the bench first |
| Kinematics slightly off | Lag or low-precision arithmetic in the loop | Faster bus, 32-bit maths |

When software patches do not fix a behaviour, stop and look for a mechanical root cause.

## 7. Printed versus machined

- Print to prove concepts and for low-stress parts and frames (a printed frame replaced carbon tubes and cut cost). SLA in a tough resin makes stiffer, cleaner test stands than FDM.
- Machine what carries flux, heat or high load: rotor back-iron in mild steel, reducer pin ring in aluminium. Secure press fits with retaining compound.
- Keep printed parts away from hot coils or bearing seats near them.
- Design for service: vents for passive cooling, output bearing inside the housing, gears changeable without full teardown, threaded inserts for mounting, unthreaded spacers in tight stacks, few screw sizes and few unique parts.
- Mind cost: a compact all-custom actuator (about $400) lost to a cheaper commercial-motor design; a capstan joint cost about $80.
- Mass grows fast as a robot scales up; start small, and check that a large robot can lift its own weight before building it.

## 8. Legs and arms

- Legs: a coaxial five-bar keeps motors at the hip and carries more load on the links; parallelogram legs worked well for bipeds; passive ankles hurt.
- Mirror parts for left and right, front and back. Identical parts are easier to assemble and wrong.
- Gait: trot with short, fast steps; use a cycloid foot path; turn by stepping at 45 degrees; on slopes shift the centre of mass over the middle of the support rather than tilting the body.
- Balance: an IMU feeding PID loops beat per-servo hobby gyros, whose fixed gain did not scale from a small robot to a large one. Retune balance gains whenever size or mass changes.
- Arms: put motors on the stationary side where possible; a motor on the forearm adds moving mass.

## 9. Carry it into the simulator (MuJoCo)

The sources give no simulation numbers; take every value from the real joint's tests or datasheets, measured where possible.

| Real property | MuJoCo parameter |
|---|---|
| Reduction ratio | actuator `gear` (or motor joint coupled to output) |
| Rotor inertia x ratio squared | joint `armature` (small for QDD and capstan, large for gearmotors) |
| Peak and sustained torque | actuator `forcerange`; use the sustained, heat-limited value for long tasks |
| Top speed | limit commands or add velocity-dependent damping; MuJoCo motors have no built-in speed cap |
| Gearbox and seal friction | joint `frictionloss` and `damping`, fitted to backdrive tests |
| FOC gains as a virtual spring | position actuator `kp` and `kv`, or a motor actuator with your own PD |
| Series spring | an extra joint between motor and output with `stiffness`, matching the real spring rate |
| Hard stops used for homing | joint `range` with `limited="true"` |
| Backlash | not modelled natively; add a small free play joint or noise only if the task is sensitive to it |
| Mirrored legs | mirror the model, do not copy one leg four times |
| Compliant foot | softer contact (`solref`, `solimp`) on the foot geom |

Check the model like the hardware: run the same spin, hold and backdrive tests in simulation and compare. If the simulated joint is stronger, faster or stiffer than the bench, fix the model before training or tuning a controller on it. Tools: MuJoCo (and Menagerie models for reference drivetrains), ODrive for the motors, ros2_control or LeRobot to drive real and simulated joints through one interface.

# Hardware: actuators, transmissions, motors, structures, legs and arms

These notes come from the auto-captions of five YouTube videos: three by Aaed Musa (AM-ACT, an internal cycloidal quasi-direct-drive actuator; AM-TEST, a 3D-printed planetary actuator and its tests; AM-DOG, the low-cost capstan-driven robot dog Cara 2.0) and two by James Bruton (JB-ARM, the first part of a force-driven SCARA arm; JB-WALK, twelve home-built walking robots from about 2004 onward). They were gathered in December 2026 with youtube-transcript-api 1.2.2. The raw transcripts are not kept (copyright); everything below is paraphrased, with at most one short quote per video. Citations are [CODE m:ss]. Auto-captions drop and mangle words, especially numbers and units; the doubtful spots are marked. None of the videos talks about simulation: the last section only says what their hardware facts mean for a MuJoCo model, and that part is the note-writer's own reasoning, labelled as such.

## 1. Actuator architecture: what a legged-robot joint is made of

- An electric robot actuator is a scaled-up hobby servo: a driving motor, a speed reducer to raise torque, and a motor controller [AM-TEST 0:34].
- A hobby servo needs a high reduction because its motor is weak; a quasi-direct-drive (QDD) actuator instead uses a high-torque brushless motor and only a small reduction, which keeps efficiency, backdrivability and speed [AM-TEST 1:52].
- QDD reductions are usually between 3:1 and 10:1 [AM-TEST 1:44]; "generally under 10:1" [AM-ACT 9:03]. Both of Musa's actuators chose about 8 to 9:1 [AM-ACT 9:01; AM-TEST 2:16]; the capstan joint is 9.6:1 [AM-DOG 5:15].
- The recipe, called the proven method for dynamic legged robots: high-torque brushless motor + low ratio + FOC controller for position, velocity and torque control, giving speed, torque and compliance [AM-DOG 3:38; AM-TEST 0:54].
- QDD is called the best fit for walking robots because it combines high torque, efficiency and compliance [AM-TEST 1:00].
- Torque density grows with the motor's air-gap radius, so flat, wide ("pancake") outrunner motors are preferred [AM-TEST 1:13; AM-ACT 1:26]. Musa phrases it as torque density being proportional to air-gap radius; treat it as the rule of thumb it is.
- Packaging: the MIT Mini Cheetah places a planetary gearbox inside the motor's stator bore; AM-ACT does the same with a cycloidal reducer, gaining about 0.9 in of length over his stacked planetary actuator [AM-ACT 0:48, 17:30].
- Actuators are the main driver of a legged robot's cost and its capability, so cost reduction starts there [AM-DOG 3:29].

## 2. Motors

- Construction: rotor of permanent magnets (poles), stator of copper coils (slots) on laminated silicon-steel sheets. Slots are a multiple of 3 (three phases); poles a multiple of 2 [AM-ACT 1:37-3:07].
- Laminations break up eddy currents, which would otherwise waste energy as heat [AM-ACT 2:39].
- A steel back-iron ring on the rotor concentrates magnet flux; magnetic viewing film shows the steel rotor's field pointing inward more strongly than a 3D-printed rotor's, meaning more torque per amp, lower speed per volt and higher efficiency [AM-ACT 2:30, 11:52-12:13].
- Configurations used: 36 slots / 40 poles (the commercial reference motor and the first build), then 36 slots / 42 poles on a 100 mm stator [AM-ACT 1:44, 5:54].
- Winding: use an online winding calculator for the slot/pole pattern [AM-ACT 4:24]. First attempt: 22 AWG, about 17 turns per slot. Second: 26 AWG split into six parallel strands, six turns each, i.e. 36 turns per slot, which was easier to wind [AM-ACT 4:19, 5:23-5:41]. Star (wye) connection chosen to match the reference motor [AM-ACT 4:45].
- Failure, twice: a stator was wound before the actuator was designed and turned out too small; the next one's end-turns overlapped the bore so the gearbox would no longer fit. Fix: design the whole actuator in CAD first, then build the motor to fit [AM-ACT 5:01, 6:02, 7:14].
- Cheap drone motors are built for speed, not torque; rewinding them with as much copper as fits about tripled their torque in AM-DOG [AM-DOG 4:33-5:07].
- Measure Kv yourself: spin the motor as a generator with another motor at a known speed (300 rpm) and read the RMS phase voltage on an oscilloscope. Built motor: 104 Kv. The commercial reference motor, sold as 90 Kv, measured 108 Kv with the same method, which both validated the test and showed the datasheet was off [AM-ACT 12:54-13:35].
- Smoke-test a hand-built motor with a cheap hobby ESC and a speed knob before putting it into the actuator [AM-ACT 12:22].
- Safety: clamp anything spinning fast. An unclamped motor's inertia caused a short that burned the microcontroller used as a 5 V regulator [AM-ACT 12:37].
- Measured specs of the internal cycloidal actuator: about 125 mm diameter, 84 mm long, about 1.2 kg (caption "1,23 G", uncertain), air gap 1.23 mm (smaller gap, more flux), phase resistance 75 mOhm, phase inductance about 41 uH, top speed about 209 rpm at 22.2 V output, peak torque about 16 Nm [AM-ACT 16:39-17:17]. The torque figures for both actuators are garbled ("16.17", "16.36%"); the planetary one is checkable: 10 lb on a 14.5 in lever is about 16.4 Nm, consistent with 16.36 Nm [AM-TEST 6:43].
- Larger motors: for the arm, options were a 2 kW hobby brushless from the Turnigy SK3 range used in openDog (size and Kv garbled in the captions) needing ODrive, encoders and an intermediate reduction, or a brushed DC gearmotor with a 71.2:1 planetary head [JB-ARM 9:15-10:06].
- Historical motor choices and what they taught: cordless-screwdriver motors were too weak for a 7 ft robot; windscreen-wiper motors (12 V, run at 5 V to go slower) worked and remain a favourite; RC servos were just strong enough on a small biped [JB-WALK 2:04, 10:38-11:49, 15:44-17:48].

## 3. Transmissions and backlash

| Reducer | Claimed strengths | Problems reported | Source |
|---|---|---|---|
| Cycloidal | Disc touches every pin, so near-zero backlash in theory; any ratio in about the same space; backdrivable at 8:1 | Eccentric disc unbalances the gearbox (vibration); prototype needed weeks of iteration on screws, bearings and spacers; built unit had far more backlash than expected | [AM-ACT 7:22-9:37, 17:44] |
| Planetary (helical-type gears, caption "cical", uncertain) | Handles high load, quiet; gears replaceable without full teardown | Needs gear clearance tuning in test prints | [AM-TEST 2:11-2:26, 3:14, 7:09] |
| Capstan (rope on two smooth drums) | Zero backlash, high transparency, low cost; not strictly a gearbox at all | Needs zero-stretch rope (DM20, a Dyneema-type line) and anchoring | [AM-DOG 0:36-0:57] |
| Belt (T5) | Simple, flexible layout | Belt stretch adds compliance | [JB-ARM 2:32, 10:26] |
| Intermediate spur gearing | Lets a fast motor drive a slow joint | Adds backlash | [JB-ARM 9:40] |
| Lead screw on threaded rod | Cheap linear actuator | Jammed, nuts came undone, motors smoked | [JB-WALK 6:46-7:48] |

- Cycloidal geometry: a fixed ring of roller pins, an eccentric shaft, and a disc whose outline is an epicycloid (draw it with equation-driven curves in CAD). Ratio equals the disc's lobe count; 9 pins and 8 lobes give 8:1. Balance it with a second disc 180 degrees out of phase [AM-ACT 7:35-8:41].
- Cycloidal versus planetary: Musa first tried a cycloidal drive in AM-TEST but it took too much room, so he used a 9:1 planetary [AM-TEST 2:11]; in AM-ACT he made the cycloidal fit by putting it inside the stator. So "which is more compact" depends on packaging, not on the reducer type alone.
- Backlash in practice comes from tolerances, not from the reducer's theory: the cycloidal drive should have had near-zero backlash and did not [AM-ACT 17:44].
- Sloppy coupling between geared motor and joint makes joints loose and slow, even with powerful motors [JB-WALK 5:20-5:35].
- Improvised gears (timing belts turned inside out on wooden formers) "almost worked" but did not mesh properly [JB-WALK 3:06].
- A gearmotor without an encoder mount is hard to control precisely; plan encoder placement before choosing the motor [JB-ARM 10:06-10:13].

## 4. Controllers, sensing and homing

- Hobby ESCs give neither constant torque nor position control; use an FOC (field-oriented control) controller, which closes loops on position, velocity or torque [AM-TEST 2:28-2:49].
- ODrive S1: onboard encoder reading a diametric magnet (8 x 2 mm) on the rotor's end; effectively turns a brushless motor into a servo with torque and velocity modes as well [AM-ACT 14:26-14:41; AM-TEST 3:08].
- Changing the controller's gains changes compliance, making the motor a virtual spring; this shock absorption is called essential for a realistic, robust gait [AM-TEST 2:51-3:04; AM-ACT 14:41-14:49].
- Cheap knock-off FOC controllers were unreliable and needed many firmware attempts before they worked [AM-DOG 9:48-10:02].
- Without absolute encoders, home on startup: drive each joint into its physical limit and detect the stop by a rise in current draw; then the joint positions are known. Cara 2.0 homes all legs at once instead of front then back [AM-DOG 10:02-10:20, 13:43].
- Older approach, for contrast: potentiometer feedback compared with a reference voltage by op-amp comparators switching relay H-bridges; end-stop switches on cable-driven joints [JB-WALK 3:22-3:39, 8:52-9:45, 15:06].
- Many slow serial buses and 8-bit precision introduced lag and may explain a kinematic model being slightly inaccurate; the planned fix was a 32-bit microcontroller (Teensy) [JB-WALK 21:46-22:08]. Cara 2.0 also uses a Teensy 4.1, a 9-axis IMU, and a 24 V battery [AM-DOG 11:44].

## 5. Force control and compliance

- Series-elastic idea: put a spring between servo and output, measure the output position (a flex sensor on the finger) and the servo position; the difference gives force. Then invert it: command force instead of position, so the joint is compliant and can be backdriven by hand unless the commanded force is raised [JB-ARM 0:14-0:52].
- Choose a kinematic layout that keeps gravity off the force-controlled joints: a SCARA arm with all joint axes vertical, so lifting and lowering do not need different forces; a linear axis handles height [JB-ARM 1:26-1:54].
- Spring hub design: a driven outer hub and an inner hub on the output shaft, joined by pairs of sprung fingers, one set each way, so preload is equal in both directions. Measure inner versus outer angle to get torque. Leave room for several springs per side to tune stiffness [JB-ARM 2:24-3:40, 4:59-6:09].
- Putting the elbow's motor on the forearm adds moving mass; accepted for rigidity [JB-ARM 6:46-7:01].
- QDD gives the same thing without a physical spring: at low gains the actuator backdrives easily; as gains rise it resists more and springs back faster; at full torque it is almost impossible to backdrive [AM-TEST 5:34-5:53]. Backdrivability was the main worry for the 8:1 cycloidal and was checked on the first prototype [AM-ACT 9:37].
- Physical compliance also helps elsewhere: a squash-ball foot for compliance and traction [AM-DOG 8:16]; bungees pulling joints against cables in early bipeds [JB-WALK 2:12, 12:06].
- Makers differ in method, not aim: Bruton adds a mechanical spring and measures its deflection; Musa uses a backdrivable low-ratio drive and controller gains.

## 6. Testing a joint

- Order used in AM-TEST: spin it, measure top speed (about 140 rpm at 9:1), toggle between two positions to see speed in a robot-like move, then compare compliance at several gain levels, then hang weights (5 lb fine, could curl it; 10 lb held but struggling, heating, could not curl), then press on a bathroom scale through a known lever (14.5 in) to get peak holding torque [AM-TEST 5:00-6:58].
- Heat is the limit under static load: at 10 lb the actuator heated a lot [AM-TEST 6:27]. In AM-ACT the coils got hot while lifting weights, the plastic housing warped, the rotor went off-centre and rubbed; no lubricant made it worse [AM-ACT 16:15-16:35].
- For cheap, unknown hardware, set up a lifetime (endurance) test of one joint early [AM-DOG 5:44].
- Prototype one joint, then one leg, then the robot [AM-DOG 5:15, 7:30].
- Build dedicated test stands; an SLA-printed stand in tough resin is described as more engineering-grade than FDM [AM-DOG 6:50-7:23].
- Measure what datasheets claim (Kv example in section 2) [AM-ACT 13:20].

## 7. 3D printing, materials and structures

- Print first to prove the concept (printed rotor, printed prototype gearbox), then machine the parts that carry flux or load: rotor in 1045 mild steel, cycloidal fixed ring in 6061 aluminium [AM-ACT 3:54, 9:14, 10:15-10:23].
- A press fit secured with retaining compound (Loctite 648) holds the fixed ring inside the stator against twisting [AM-ACT 10:57-11:21].
- Printed housings soften with coil heat; keep heat away from printed bearing seats or use metal there [AM-ACT 16:23].
- Design for service: air vents in the lower housing for passive cooling, output bearing inside the housing so no cover is needed, gears replaceable without full disassembly, threaded inserts for mounting options [AM-TEST 6:58-7:13; AM-ACT 13:47].
- Build-ease: use unthreaded spacers in tight stacks; assemble the magnetic rotor carefully because it snaps to the stator [AM-ACT 14:03-14:22].
- Cost: the internal cycloidal actuator cost almost $400, so it was judged not practical despite being compact; the capstan joint cost $80 [AM-ACT 17:57-18:07; AM-DOG 5:24].
- Cara 2.0 replaced carbon-fibre tubes with printed frame structures to cut cost, and put all electronics in one box instead of front and back compartments [AM-DOG 11:07-11:44].
- Mass grows quickly as a robot is scaled up; a balsa robot was more flexible than expected; a 7 ft wooden robot was too heavy to lift itself and would not fit through a door [JB-WALK 2:51, 13:48-13:56].
- 3D printing and CAD changed what was buildable for Bruton; earlier parts were hand-filed aluminium, plywood, hot-water plastic and threaded rod [JB-WALK 16:24-18:09].

## 8. Legs, arms and mechanism design

- Leg: Cara uses a coaxial five-bar linkage, which takes more load on the links than a standard robot-dog leg. The redesign cut asymmetric parts, removed 13 screws and reduced screw sizes [AM-DOG 7:38-8:16].
- Foot: a TPU foot was torn to shreds on anything but smooth floors; a squash ball gave compliance and traction [AM-DOG 8:02-8:16].
- Mirror symmetry failure: making all four legs identical eased assembly but made left/right and front/back mechanically asymmetric; the robot always veered left, no software patch fixed it, and the body was stiffer twisted one way than the other. Fix: mirrored left/right and front/back legs. Lesson given: when software patches do not fix it, do root-cause analysis on the mechanism [AM-DOG 14:43-16:17]. Quote: "all four legs were designed to be identical" [AM-DOG 15:52].
- Gait details: trot with shorter, faster steps for stability; a cycloid step trajectory looks natural; turn by stepping at 45 degrees, not sideways; on slopes, tilting the body opposite the incline did nothing, shifting the centre of mass over the middle of the support did [AM-DOG 10:48, 13:52-14:34].
- Inverse kinematics lets the foot move in straight lines and step in any direction [AM-DOG 10:20-10:48].
- Customer survey targets: about $1,000, under 20 lb, durable. Result: cost cut by more than half from about $3,000 (target missed), 13 lb lighter, 1.8 ft/s walking, 4.5 in jump, 15 lb payload [AM-DOG 2:55-3:29, 19:23-19:51].
- Parallelogram legs worked better than the alternatives Bruton tried; abandoning them on Android 12 he calls a bad idea, along with passive ankles [JB-WALK 4:04, 18:27-19:01].
- Stabilisation that worked on a small biped did not scale: RC heading gyros (one per servo) could only be tuned so far, and the gain that suited the small robot did not suit the tall one. An IMU feeding PID loops was the first walker that really stayed balanced [JB-WALK 16:57-17:40, 18:52-19:43].
- Start small: human-size first attempts failed repeatedly; a small servo biped walked repeatably [JB-WALK 3:55, 17:32].
- Pneumatics were strong enough but needed solenoid valves and a compressor, which were too expensive then [JB-WALK 5:43-6:40].
- Mechanisms that work first time come from accumulated experience with what works [JB-WALK 23:18-23:37].
- Arm structure: welded 50 mm box-section steel stand with adjustable feet, printed clamps holding by friction, CNC aluminium plates, 20x20 extrusion joining hubs; two spring hubs back to back form shoulder and elbow [JB-ARM 1:54-2:12, 6:39-7:14, 7:54-8:47].
- Disagreement or contrast: Musa favours low-ratio, backdrivable drives (QDD, capstan) for dynamic legs; Bruton's early walkers used high-ratio geared motors and position control and were slow and sloppy, and for the arm he weighs a 71.2:1 gearmotor against a fast brushless with extra gearing, adding a physical spring for force sensing instead.

## 9. What this means for a simulator model (note-writer's reasoning, not from the videos)

The videos give no simulation advice. Read against MuJoCo's actuator model, their hardware facts suggest:

- Model the reduction explicitly (`gear` on the actuator, or a motor joint coupled to the output) so torque limits and speed limits scale with the real ratio (8:1, 9:1, 9.6:1 here).
- Reflected rotor inertia (rotor inertia times ratio squared) belongs in `armature`; it is small for QDD and capstan joints and large for high-ratio gearmotors. The videos give no inertia values.
- Backlash and the measured mismatch between theory and build (cycloidal) mean friction and deadband should come from tests of the real joint, not datasheets; the Kv example shows datasheets can be about 20% off.
- Peak torque from a static hold test (about 16 Nm here) is a short-term figure limited by heat; set `forcerange` lower for sustained motion.
- QDD "virtual spring" behaviour maps directly to a position actuator's stiffness and damping (`kp`, `kv`); a series-elastic joint like Bruton's needs an extra joint with a spring between motor and output.
- Homing against hard stops implies modelling joint range limits as real contacts or limits.
- Mirror-image legs must be mirrored in the model too; copying one leg four times reproduces the asymmetry bug.

## Weak or unusable transcripts

- All five are usable. AM-ACT and AM-TEST have garbled torque numbers and a long music-only test section (AM-ACT 15:01-16:07, AM-TEST 3:25-4:58). JB-ARM has many wrong words ("false" for force, "Hobie" for hub, "Lior" for motor). JB-WALK is mostly history, with practical lessons scattered; motor and part names are often mangled. AM-DOG's build montage (16:32-19:23) has no speech.

## Videos

| Code | Maker | Title | URL |
|---|---|---|---|
| AM-ACT | Aaed Musa | I Built an Internal Cycloidal Robotic Actuator | https://youtu.be/GakFB8Tdd98 |
| AM-DOG | Aaed Musa | I Built an Even Better Robot Dog | https://youtu.be/GFLa1b1juUo |
| AM-TEST | Aaed Musa | I Built a Robotic Actuator... Lets Test it! | https://youtu.be/gxXatMr0LX4 |
| JB-ARM | James Bruton | Building a Force Driven Robot Arm #1 | https://youtu.be/1oVEH2k6rjY |
| JB-WALK | James Bruton | My Walking Robotic History | https://youtu.be/JWvH5PHKK74 |

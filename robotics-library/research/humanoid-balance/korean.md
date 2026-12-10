# Humanoid balance while reaching: Korean sources

One Korean source. **KO-PARK** is an engineer's talk with audience and online Q&A: Professor Jaeheung Park (박재흥) of Seoul National University, whose lab built the 180 cm torque-controlled humanoid DOKKAEBI, giving a 2025 survey of humanoid walking (from the closing remarks, a Korean event held shortly before the Humanoids conference in Korea). It is a history-and-overview lecture organised around hardware, contact and planning, with a few clips of his own lab's results. It was transcribed with Whisper `medium` in Korean, then translated to English by Claude (`out/transcripts/KO-PARK.txt`, not in git). Confidence: medium to high for the argument and every balance-relevant claim. Whisper garbled nearly every loanword and name (보행 as 고행, actuator as 에크웨이터/액체이터, ZMP as DMP/GNP/GAP, linear inverted pendulum as 리니어 인버키드 펜들론, Cassie as 캐시, sim-to-real as 심트 리얼, harmonic drive as 하모니키업), which are corrected from context. A few phrases stay uncertain and are marked in the translation: the name of the robot shown at 1:51, the lab behind the 20-year-old actor-critic result (38:24), the 2021 and 2022 learning milestones (39:40-39:53), and the robot named "BALKE" (taken as Valkyrie). Command rates spoken as "200 kHz" are read as 200 Hz. The video did not play at one point (42:13-42:28), so the push-recovery and stair clips that follow are known only from his narration.

## Centre of mass

- The classic route: a 33-DoF humanoid cannot be planned whole in real time, so it is reduced to a linear inverted pendulum, one 2-DoF model per sagittal and lateral direction, linearised because even the plain pendulum was too slow to solve [KO-PARK 27:42-29:07]. [claimed]
- The balance rule is to keep the ZMP (the centre of pressure, measured at the sole) inside the foot; he calls this the textbook approach and stresses that it is conservative but safe [KO-PARK 29:11-29:28, 30:51-31:03]. [claimed]
- CoM trajectories were first generated offline; by the 2000s preview optimisation looked about 1.5 s ahead (one or two steps), then inverse kinematics turned the CoM plan into joint angles sent at about 200 Hz [KO-PARK 29:36-30:34]. [claimed]
- Planning must look ahead, because a robot that ignores the future falls; that, plus the constraints, is what makes whole-body planning so expensive [KO-PARK 27:55-28:08]. [claimed]
- LIPM assumes the upper body does not move, so older robots kept the torso still or moved it only while standing; newer methods add angular momentum, a flywheel-type model, or LIPM combined with whole-body IK [KO-PARK 31:15-31:59]. [claimed]
- His lab generates capture-point or CoM trajectories with LIPM, adds upper-body angular momentum, and re-plans footsteps in real time, all as optimisation [KO-PARK 32:58-33:16]. [shown, from his narration of his lab's clip]
- The open question in model-based control is whether a full-DoF model can be solved in real time by optimal control; if so it might beat learning, but no one can yet tell [KO-PARK 32:10-32:48, 33:42-33:53]. [claimed]
- A middle route: learn where the solution usually lies (a good initial guess) from many offline solves, then search only near it at run time [KO-PARK 34:06-34:37]. [claimed]

## Foot contact

- What distinguishes a humanoid from a manipulator is that the feet carry the whole weight and take an impact at every step, so the ankle actuator must be the strongest while the leg must stay light [KO-PARK 2:51-3:08, 8:17-8:45]. [claimed]
- Legs have standardised on 6 DoF (3 hip, 1 knee, 2 ankle). With 5 DoF a leg can walk but cannot stand on one foot, only pass through single support briefly; Unitree and Cassie drop ankle roll to save weight [KO-PARK 7:16-7:53, 9:19-9:31, 21:49]. [claimed]
- ASIMO's success rested on foot force/torque sensors whose readings modulate the leg joints to soften impact, which he calls impedance control applied to legs [KO-PARK 23:22-23:50]. [claimed]
- 2000s robots used BLDC motors with harmonic drives (no backlash, very precise position control) and measured the ZMP with F/T sensors [KO-PARK 12:22-13:38, 15:00-15:10]. [claimed]
- Joint torque sensors move impact sensing to every joint and open the way to whole-body dynamics models (DLR TORO, Toyota, Honda's later robot) [KO-PARK 18:31-19:18, 24:11-24:34]. [claimed]
- DOKKAEBI is driven by open-loop joint torque commands rather than position commands, giving compliant motion, demonstrated without force/torque sensors [KO-PARK 14:20-14:40]. [shown]
- Light QDD and Cassie-style legs absorb impact partly in the joints themselves and allow joint torque control [KO-PARK 25:43-25:56]. [claimed]
- Springs (series elastic) absorb impact but make the legs wobbly and very hard to control; Valkyrie and IIT's robot walked only slowly [KO-PARK 19:51-20:41]. [claimed; "Valkyrie" is a correction of Whisper's "BALKE"]

## Arm and upper-body motion

- Reaching for or manipulating an object while balancing is barely covered. The talk is about walking; the upper body enters only as a balance aid and as a future direction.
- Under LIPM the upper body cannot move without breaking the model; angular-momentum and flywheel extensions are what let the torso move [KO-PARK 31:15-31:48]. [claimed]
- His lab's optimiser moves the upper body as one of two responses to a large disturbance (the other is stepping) [KO-PARK 33:21-33:30]. [shown, from narration]
- Learning locomotion and manipulation together is a very recent research direction, as is learning many skills at once [KO-PARK 40:50-41:04]. [claimed]
- Model-based versus learned: model-based work long split impact control and motion generation into separate algorithms combined at run time; RL is close to an end-to-end attempt to solve both at once [KO-PARK 35:22-36:03]. [claimed]
- RL designs differ by what is learned: free end-to-end (hard), guided by motion capture or another robot's gait, hybrid (learn only e.g. landing, model-based for the rest), or hierarchical over three levels: where to step, how to move, how to handle impact [KO-PARK 36:21-38:02]. [claimed]
- Hardware split: arms need precision, so they follow collaborative-robot designs (harmonic drives); a learning-friendly drive is used for the lower body [KO-PARK 49:34-49:51]. [inferred: the sentence is ambiguous about which drive goes where]
- Precise manipulation is not yet possible on current humanoids, even with harmonic drives [KO-PARK 50:11-50:19]. [claimed]

## Disturbances

- Impact is a disturbance at every step, not an occasional one; this is his main reason why humanoid hardware and control differ from manipulators [KO-PARK 2:25-3:19]. [claimed]
- His lab estimated external forces without force/torque sensors by combining a momentum observer with an LSTM (MOB-Net), during walking, impacts to the body and hand guidance [KO-PARK 24:41-25:28]. [shown; "hand guidance" uncertain]
- Large disturbances applied from above or through the sole are handled by moving the upper body or changing footsteps, computed by optimisation [KO-PARK 33:21-33:30]. [shown, from narration]
- A learned joint-torque policy (no per-joint PD loop) recovers from pushes and climbs stairs blind, without a camera, including higher steps [KO-PARK 41:59-42:58]. [shown, from narration; the clip had playback problems]
- Learned policies handle rough terrain to a degree blind and better with vision; vision-based learning is just beginning [KO-PARK 40:00-40:16, 44:19-44:26]. [claimed]
- Slips and loads in the hand: not covered.

## Recovery

- Stepping: real-time footstep change is one of his optimiser's responses to large disturbances [KO-PARK 33:13-33:30]. [shown, from narration]
- Push recovery by a learned torque policy [KO-PARK 42:44-42:47]. [shown, from narration]
- Falling safely and standing up: not covered.

## Engineering failures and how they were resolved

- **Not knowing whether hardware or control was at fault** [KO-PARK 13:07-13:47]: before ASIMO, hardware swung between hydraulics and motors and nobody could tell what was failing. Resolved by standardising on BLDC plus harmonic drive to remove backlash, so the remaining problem was clearly control. [claimed]
- **The ankle dilemma** [KO-PARK 8:17-9:13]: light legs need a strong ankle motor. Early humanoids could not solve this in hardware, so they relied on control with existing motors, which he says made progress slow. Lighter hardware has since sped it up. [claimed]
- **Weight everywhere** [KO-PARK 5:20-5:49]: humanoids failed for 30 years because actuators, electronics, computers, sensors and batteries all had to get light at once; only in the 2020s did they all become good enough. [claimed]
- **LIPM too restrictive** [KO-PARK 31:36-32:08]: robots could only walk slowly with a still torso. Fixed in part by richer models (angular momentum, flywheel, whole-body IK); real-time full models remain unsolved. [claimed]
- **Spring legs wobble** [KO-PARK 20:12-21:26]: series-elastic bipeds walked slowly and were too hard to control with spring models and energy methods. Unresolved; he suggests RL might now make such hardware work but they are hard to build. [claimed]
- **Hydraulics was expected to win but was too hard** [KO-PARK 17:47-18:26]: after Atlas, many expected hydraulics to dominate, but few could master the actuator itself. [claimed]
- **RL succeeded only in simulation** [KO-PARK 39:09-39:22]: in 2018 deep RL walking worked only in simulation; in 2020 domain randomization carried it to the real robot. [claimed]
- **Sim-to-real with harmonic drives** [KO-PARK 48:29-49:32]: harmonic drives have friction and compliance that must be modelled, which is why QDD is preferred for learning. His lab nonetheless trained torque control in simulation and transferred it to BLDC plus harmonic-drive hardware; harder than with QDD but not impossible. [claimed; his lab's results are shown elsewhere in the talk but this transfer claim is not tied to a specific clip]
- **Learning from human motion** [KO-PARK 43:13-43:41]: human motion-capture data differs from robot data; training on trajectories from his lab's model-based walker was much faster, and starting from no reference motion takes far longer. [claimed]
- **Reward tuning** [KO-PARK 45:09-45:24]: reward functions are tuned endlessly, like PD gains; reducing that tuning is open, and he expects to borrow techniques from quadrupeds. [claimed]
- **Changed kinematics** [KO-PARK 52:24-52:48]: domain randomization covers modest changes such as leg length, but transferring to a robot with different kinematics would need learning at the task level, not the joint level. Unresolved. [claimed]

## What this community emphasises

Weak as a sample (one lecture), but distinctive in three ways. First, a strongly hardware-first reading: every era of control is explained by what actuators allowed (hydraulic, BLDC plus harmonic drive, torque sensors, springs, low-gear QDD), and QDD's popularity is credited mainly to easier sim-to-real. Second, Park defends model-based optimisation and torque control on conventional harmonic-drive hardware against the QDD-plus-RL consensus, and favours hybrids (learned observers, learned initial guesses, RL trained on model-based gaits). Third, an explicitly national framing: Korea's lag behind the US and China is "at most five years" in learning, and the US explores many hardware routes while China has settled on QDD. There is little on reaching while balancing, and nothing quantitative beyond command rates and preview horizons.

## Videos

| Code | Speaker or channel | Title | URL | Length | Source type |
|---|---|---|---|---|---|
| KO-PARK | Jaeheung Park (박재흥), Seoul National University | 2025 휴머노이드 로봇의 보행 (humanoid walking, 2025) | https://youtu.be/6l3WGEo_BTE | about 54 min (from transcript) | Engineer's talk with Q&A |

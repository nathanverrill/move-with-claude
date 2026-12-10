# Humanoid balance while reaching: Japanese sources

Two Japanese sources. **JA-KAJITA** is an engineer's talk with audience Q&A: Shuji Kajita of AIST, at the "このロボットがすごい2015" forum, recounting Team AIST-NEDO's run with HRP-2 Kai at the 2015 DARPA Robotics Challenge (DRC) finals. **JA-HONDA** is a short promotional narration from Honda R&D explaining the posture stabilisation control of its biped humanoids. Both were transcribed with Whisper `medium` in Japanese, then translated to English by Claude (`out/transcripts/<CODE>.txt`, not in git). Confidence: JA-HONDA is high, though Whisper garbled the control names ("モゼルゼッテインピー" for model ZMP, "状態" for 上体, upper body), which are corrected from context; the name of the overall scheme is uncertain. JA-KAJITA is medium to high for the gist and every balance-relevant claim, but Whisper mangled many names and loanwords (DARPA, AIST, NEDO, KAIST, JAXON, CHIMP); a few phrases stay uncertain and are marked in the translation. Kajita's talk is about the competition, not balance theory, so it adds failures and lessons more than methods.

## Centre of mass

- Honda's stabiliser has three layers, and the middle one, model ZMP control, acts on the planned motion, not the real robot: it adds a virtual external force to the internal model that generates the target motion [JA-HONDA 0:47].
- That virtual force strongly accelerates the model's upper body in the direction the robot is falling; the real robot's posture then recovers, like a runner rising out of a crouching start [JA-HONDA 0:51, 1:02].
- The target ZMP is the pivot about which the foot-level control works [JA-HONDA 0:31].
- Capture point, centroidal momentum and LIPM: not covered.
- JA-KAJITA: not covered (balance control is named only as the thing that failed, [JA-KAJITA 13:17]).

## Foot contact

- Ground reaction force control rotates the feet about the target ZMP, "as if tilting a surfboard", to generate bracing force and absorb floor unevenness [JA-HONDA 0:31-0:43].
- This is the first line of defence, modelled on a person first trying to hold their ground with their feet [JA-HONDA 0:00, 0:47].
- Landing position control changes where the next foot lands, to bring the upper body and feet back into their proper relation after model ZMP control has shifted the body [JA-HONDA 1:09-1:17].
- HRP-2 Kai's legs were lengthened 10 cm and its neck lengthened so the head laser could see the ground at its feet; rough terrain was crossed by measuring the floor with the laser range finder [JA-KAJITA 5:12-5:33, 13:07].
- The robot's state shown to the operator is reconstructed from force sensors and joint angles [JA-KAJITA 9:24].

## Arm and upper-body motion

- In the plug task a wall stood right beside the robot; a careless arm motion would hit it, and a hand contact with the wall would make the robot fall [JA-KAJITA 12:16-12:30].
- So the operator checked, before each motion, whether it would clear the wall and still grasp the plug: collision-avoidance and balance safety were judged by the human, not by a whole-body controller [JA-KAJITA 12:30-12:39].
- Arm reach was lengthened 10 cm to match the longer legs [JA-KAJITA 5:18].
- The wrist turns only about ±180°, so the valve could not be spun continuously and took longer [JA-KAJITA 11:52].
- The valve task was semi-automatic (the robot recognised the valve, the operator gave key points); door-knob location was clicked in by hand with a mouse [JA-KAJITA 10:02, 11:41].
- In Honda's scheme the upper body is used as a balance actuator: the model's upper body is accelerated toward the fall to restore posture [JA-HONDA 0:51].
- Whole-body optimisation versus learned policies: not covered. Kajita says all behaviour, including not falling, must be explicitly programmed in advance; no robot thinks for itself, not even ASIMO [JA-KAJITA 18:48-19:38].

## Disturbances

- Honda's layers are ordered by disturbance size: foot bracing for small ones, model ZMP for larger ones it cannot brace against, foot placement to clean up [JA-HONDA 0:00-0:22, 0:47].
- Uneven floors are absorbed by ground reaction force control [JA-HONDA 0:43].
- Unplanned contact (the hand hitting a wall) is treated as a fall risk to avoid, not a disturbance to absorb [JA-KAJITA 12:26].
- Rough terrain was sensed with the head laser range finder [JA-KAJITA 13:07].
- Environmental conditions caused failures: the robot broke down in direct sun above 30 °C in Las Vegas [JA-KAJITA 7:43].
- Communications were a constraint: 9600 bps always-on command link, and a 300 Mbps data link that blacked out for 30 s at a time [JA-KAJITA 8:31-8:56].
- Pushes and slips: not covered.

## Recovery

- Stepping: Honda corrects the next landing position after the upper-body correction [JA-HONDA 1:17]. The human model is explicit: brace first, then stumble a step or change stride [JA-HONDA 0:00-0:05].
- DRC rules forbade safety tethers; a fallen robot had to get up by itself, and staff help cost a 10-minute penalty [JA-KAJITA 4:31-4:44].
- Kajita: no robot at the DRC had a working program for doing something when about to fall [JA-KAJITA 19:48-19:56].
- University of Tokyo's JAXON fell and then went on to climb the stairs, which Kajita singles out as a feat [JA-KAJITA 14:51-15:05].
- His main lesson: robots must be hard to knock over and hard to break when they do fall [JA-KAJITA 16:18].
- Falling safely and standing up as techniques: not covered beyond these remarks.

## Engineering failures and how they were resolved

- **Fall at the end of rough terrain** [JA-KAJITA 13:17-13:30]: balance control failed and HRP-2 Kai fell. Not resolved; the point still counted because the robot had already crossed the yellow line.
- **Robots fell one after another at the DRC** [JA-KAJITA 15:54-16:12]: HRP-2 Kai, KAIST's robot, an Italian robot and others fell and were badly damaged. Cause given: no team had programmed a response to an imminent fall [JA-KAJITA 19:52]. Proposed fix, not yet done: design robots that rarely fall and survive falls.
- **Overheating** [JA-KAJITA 7:43-7:52]: the robot broke down in direct sun in Las Vegas. Fixed by testing under a parasol.
- **Leaving the car** [JA-KAJITA 10:47-11:05]: the team did not trust the robot to get out of the car, so crew lifted it out and took the 10-minute penalty.
- **Plug task** [JA-KAJITA 12:16-13:03]: risk of the arm hitting the adjacent wall and toppling the robot. Handled by the operator checking each motion; the hand still caught the plug and dropped it, but it had stayed in long enough to score.
- **Valve** [JA-KAJITA 11:57]: limited wrist rotation slowed the task; worked around, not fixed.
- **Unreliable data link** [JA-KAJITA 8:46-8:56]: frequent 30 s blackouts. Handled by a minimal setup (one laptop and a mouse) and commands over the slow, always-on link.
- **Frequent damage in testing** [JA-KAJITA 6:40]: the robot often broke or fell during experiments; the team repaired it themselves.
- **Design trade-off** [JA-KAJITA 20:40-21:11]: legged balance was a handicap. The winners avoided it: KAIST's robot kneels into a wheeled mode, CMU's CHIMP runs on tracks.

## What this community emphasises

The two sources are weak as a sample but point the same way: balance as a layered, model-based control problem (ZMP and an internal target model) built on top of a hand-programmed motion. Honda frames it as systematising the mechanism behind a human's brace-then-step reflex, not imitating its surface. Kajita, a leading ZMP researcher, is frank that no one at the DRC had real fall handling, that autonomy was mostly human operators with a mouse, and that the lesson is hardware and control that are fall-resistant and fall-tolerant. There is nothing on learning, and nothing quantitative.

## Videos

| Code | Speaker or channel | Title | URL | Length | Source type |
|---|---|---|---|---|---|
| JA-KAJITA | Shuji Kajita (梶田秀司), AIST | 梶田秀司 / このロボットがすごい2015 (HRP-2 and Team AIST-NEDO at the DARPA Robotics Challenge) | https://youtu.be/78LDlIqonDU | about 22 min (from transcript) | Engineer's talk with Q&A |
| JA-HONDA | Honda R&D | The Development of Honda Humanoid Robot | https://youtu.be/F85MXbnNY2o | about 1.5 min (from transcript) | Promotional / explanatory narration |

# Humanoid balance while reaching: four languages compared

Shared question: **How does a humanoid maintain balance while reaching for and manipulating an object?** Notes per language: [mandarin.md](mandarin.md), [japanese.md](japanese.md), [korean.md](korean.md), [italian.md](italian.md). Tags: **[shown]** the video shows it working, **[claimed]** the speaker states it, **[inferred]** my reading. Mandarin, Japanese and Italian were written before the tags were added to the brief; the tags given for them here are mine.

## The sources were the main variable

| Language | Sources | Kind | Technical value |
|---|---|---|---|
| Mandarin | ZH-SONIC (ZH-CURR had no speech) | A Chinese channel's commentary on NVIDIA's SONIC paper | Low: English-language research retold, with no centre-of-mass, contact or recovery content |
| Japanese | JA-HONDA, JA-KAJITA | Honda's own explanation; Kajita's talk on his DRC run | High: a method (Honda) and a frank account of failures (Kajita) |
| Korean | KO-PARK | Jaeheung Park's 54-minute lecture on humanoid walking | High: history, model limits, his lab's learning results |
| Italian | IT-TEDX, IT-INTV | Daniele Pucci, a TEDx talk and an interview | Low to medium: a viewpoint, little method |

The two sources that are engineers explaining their own work (Kajita, Park), plus Honda's narration, gave nearly all the usable knowledge. A video about humanoids is not the same as a source of humanoid engineering knowledge; choose talks by the engineer, in any language, before commentary.

## The rubric across languages

| | Mandarin | Japanese | Korean | Italian |
|---|---|---|---|---|
| **Centre of mass** | Not modelled: balance is left to a learned tracking policy; pelvis height commandable 0.3–0.8 m [ZH-SONIC 8:34] [shown] | Honda's model ZMP: a virtual force on the *planned* motion's model accelerates the upper body toward the fall, and the real robot recovers [JA-HONDA 0:47–1:06] [claimed] | The pendulum model (LIPM) assumes a still torso; reaching needs angular-momentum or flywheel terms, or whole-body IK [KO-PARK 31:15–31:59] [claimed] | Put the foot where the pendulum would come to rest upright (capture point, unnamed) [IT-TEDX 8:39] [claimed] |
| **Foot contact** | Not covered | Feet tilt about the target ZMP "like a surfboard" to brace and absorb uneven floor [JA-HONDA 0:31–0:43] [claimed] | ZMP measured with F/T sensors; a 5-DoF leg can walk but not stand on one foot [KO-PARK 7:16–7:53] [claimed] | Balance is control of contact forces, since internal forces make accelerations [IT-TEDX 7:09–7:33] [claimed] |
| **Arm and upper body** | Operator drives the arms in VR; the policy plans the legs [ZH-SONIC 9:35] [shown] | Upper body used as a balance actuator [JA-HONDA 0:51]; at the DRC a human checked every arm motion for wall clearance, because a hand touching the wall would topple the robot [JA-KAJITA 12:16–12:39] [claimed] | Large pushes handled by upper-body motion or re-planned steps, from capture point plus upper-body angular momentum, solved as an optimisation [KO-PARK 33:13–33:30] [shown, by narration] | Human motion capture should record interaction forces as well as poses [IT-INTV 9:29–10:13] [claimed] |
| **Disturbances** | Not covered | Responses layered by size: brace with the feet, then model ZMP, then change the landing [JA-HONDA 0:00–0:22] [claimed] | External force estimated without F/T sensors by a momentum observer plus LSTM (MOB-Net) [KO-PARK 24:41–25:28] [shown, by narration] | Compliance first: a touch must neither topple the robot nor hurt the person; force sensors say how hard, skin says where [IT-TEDX 6:51–8:05] [claimed] |
| **Recovery** | Not covered | No DRC robot had a working response to an imminent fall [JA-KAJITA 19:48–19:56] [claimed]; Honda steps last [JA-HONDA 1:09–1:17] | A torque-output learned policy (no joint PD) recovers from pushes and climbs stairs blind [KO-PARK 41:59–43:41] [shown, by narration] | Not covered |

**Complementary or overlapping?** Complementary, along one axis. Japanese gives the model-based layering (brace, shift the upper body, step) and its failure in the field. Korean explains why that layering breaks when the torso moves and how learning is now replacing parts of it, one phase at a time. Mandarin, via NVIDIA, gives the end point of that shift: one large learned tracker, with the arms left to a human operator. Italian adds the force and compliance view of contact that the others leave out. No two languages answered the same sub-question the same way, and none answered how a reach is coordinated with the legs in detail.

**Two real disagreements:**
- **Hardware for learning.** Pucci credits low-ratio, transparent actuators for reinforcement learning reaching the real robot [IT-INTV 22:43–23:17] [claimed]. Park says his lab transferred torque control learned in simulation to conventional harmonic-drive joints: harder, but not impossible [KO-PARK 48:29–49:32] [claimed].
- **What to imitate.** SONIC trains on human motion capture at scale [ZH-SONIC 2:02–2:14]. Park found training on his own model-based walker's trajectories much faster than training on human motion [KO-PARK 43:13–43:41] [claimed].

## Engineering failures, across languages

| Failure | Cause | Resolution | Source |
|---|---|---|---|
| Robots fell one after another at the DRC | No fall response had been programmed | None in time; lesson: hard to knock over, hard to break | [JA-KAJITA 15:54–16:12, 19:48] [claimed] |
| Arm motion near a wall risked a fall | Unplanned hand contact; no controller checked clearance | A human checked each arm motion | [JA-KAJITA 12:16–12:39] [claimed] |
| Robot overheated in the sun | Desert heat above 30 °C | Tested under a parasol | [JA-KAJITA 7:43–7:52] [claimed] |
| Slow walking with a still torso | LIPM's assumptions | Angular-momentum terms, whole-body IK; real-time full model still open | [KO-PARK 31:36–32:08] [claimed] |
| Could not tell hardware faults from control faults | Hydraulics and motors swapped back and forth | Standardise on BLDC plus harmonic drive | [KO-PARK 13:07–13:47] [claimed] |
| RL worked only in simulation (2018) | Sim-to-real gap | Domain randomisation (2020) | [KO-PARK 39:09–39:22] [claimed] |
| Rewards conflicted as motions were added | One hand-built reward per motion | Track motion-capture frames as the single task | [ZH-SONIC 1:22–2:14] [claimed] |
| Learned robot did unpredictable things | Behaviour learned from human data | Human always connected, curated data, guardrails | [IT-INTV 16:32, 29:05–29:48] [claimed] |

## What is new against the English library

The English library (`research/*.md`, `skills/`) had nothing on ZMP, capture point, LIPM, layered balance, upper-body balance, fall response or force estimation. It overlaps only on transparent actuators and compliance (`hardware.md`, `actuators-and-mechanisms`) and on a fall as an episode termination (`sim-to-real`). So almost everything above is new *to this library*.

Being honest about the wider world: ZMP, capture point, LIPM and SONIC are well documented in English papers, and gathering English controls talks would have found them. What looks hard to get in English is the first-hand, candid material:

1. Kajita's account that DRC robots had no fall response, and that a human, not a controller, kept the arm off the wall [JA-KAJITA 12:16–12:39, 19:48–19:56].
2. Park's lab results: torque-control learning carried over to harmonic-drive joints, and model-based trajectories beat human motion capture as training data [KO-PARK 43:13–43:41, 48:29–49:32].
3. Honda's plain description of model ZMP as acting on the *planned model*, not the robot [JA-HONDA 0:47–1:06].

## The one insight that changes a humanoid experiment

**When a humanoid reaches, the event that ends the run is often not a loss of balance on its own; it is an unplanned contact by the arm, with no fall response behind it** [JA-KAJITA 12:16–12:39, 19:48–19:56]. Park explains why it is hard: reaching breaks the still-torso assumption of the usual balance model [KO-PARK 31:15–31:59]. Honda shows the response a controller should have: graded layers, with the step last [JA-HONDA 0:00–1:17].

For Claude Code this changes how a humanoid reach experiment is set up and judged [inferred]:
- Put an obstacle near the reach path (a wall or a shelf edge). Report unplanned arm contact as its own result, as the tabletop task already reports `arm_has_touched`.
- Push the robot mid-reach at graded strengths, and record which response fired: brace, upper-body shift or step.
- Count falls, and what happens after one, as results, not only as a reason to end the run.

## The pipeline

| Step | Cost |
|---|---|
| Whisper `medium` on the CPU (M1 Pro) | 2 h 13 min of audio in 1 h 54 min |
| Lost | ZH-CURR: music only; Whisper invented names |
| Translation and notes, one agent per language | 1.5–5 min each; 52k–108k tokens each |

The cost is in transcription. The agents are cheap. The quality depends on choosing the sources.

## Verdict

The pipeline works: speech in four languages became cited, tagged notes. Crossing languages paid off where the source was an engineer explaining their own work (Japanese, Korean). It paid off little where the source was commentary (Mandarin) or outreach (Italian). The next round should pick original engineering talks first, whatever the language, before adding languages or agents. Nothing here has been turned into a skill yet.

# Mandarin sources: humanoid balance while reaching and manipulating

Two Mandarin videos were chosen; only one has usable speech. ZH-SONIC is a narrated commentary by the channel Agent 创世纪 ("Agent Genesis"). It walks through NVIDIA's SONIC paper on whole-body humanoid control and is close to a paper summary in promotional tone, not an engineer's talk. ZH-CURR (机器之心 / Synced, on Curr-0) has music and no narration. Whisper produced only a hallucinated list of personal names for it, so it was not translated and contributes nothing below. ZH-SONIC was transcribed with Whisper `medium` and translated into English by Claude (`out/transcripts/ZH-SONIC.txt`, not in git). The translation is high-confidence. The narration is scripted, clear Mandarin, and Whisper's errors were mostly homophones that are easy to fix from context: 动补→动捕 (motion capture), 推力→推理 (inference), 巨身→具身 (embodied), 自制→自治 (autonomy), 臂环→闭环 (closed loop). A few remain uncertain and are marked in the translation: "ANi-2 Track" (probably Any2Track), 集连延迟 (a latency term, probably end-to-end or cascaded), and 物理仿生 (probably "physics-simulated"). Because the source is one commentary, every claim below is the narrator's account of NVIDIA's work, not first-hand engineering testimony.

## Centre of mass

- No model of the centre of mass is described. There is no talk of ZMP, capture point, centroidal momentum or LIPM. Balance is left implicit in a learned motion-tracking policy trained on human motion capture [ZH-SONIC 1:52, 2:06].
- The policy can be commanded to hold pelvis height anywhere from 0.3 m to 0.8 m, which takes the robot smoothly from standing to a deep squat [ZH-SONIC 8:34, 8:39]. The narrator says it keeps whole-body balance in confined spaces while doing so [ZH-SONIC 8:58].
- How the centre of mass is estimated or planned: not covered.

## Foot contact

- The boxing demo includes footwork alongside punches and blocks, all from one policy rather than stitched preset clips [ZH-SONIC 7:54, 7:59].
- Omnidirectional crawling at a commanded speed from 0 to 0.5 m/s is shown as stable [ZH-SONIC 8:44, 8:49].
- Support polygon, contact forces, ground-reaction or force control: not covered.

## Arm and upper-body motion

- This is the source's main point. A single learned policy replaces task-specific controllers with hand-built rewards. The narrator says hand-designed rewards conflict more as motion types are added, until they cannot be reconciled [ZH-SONIC 1:17, 1:34]. Imitating human motion capture gives a dense per-frame training signal and needs no hand-designed reward [ZH-SONIC 2:02, 2:14].
- In VR teleoperation, precise operator control of the arms is fused with lower-body motion that the system plans itself [ZH-SONIC 9:35]. A simple three-point tracker or full-body capture both work [ZH-SONIC 9:30]. This is the clearest answer in the source to reaching while staying balanced: the human drives the arms and the policy keeps the legs and balance.
- A "Universal Token Space" maps VR, human video, text, music and VLA outputs into one policy, with no retraining per task and no separate retargeting step [ZH-SONIC 4:27, 4:48, 4:52].
- A "Universal Kinematic Planner" turns motion targets into joint commands. Inference latency is under 5 ms on a laptop and 12 ms on a Jetson Orin, and the planner replans about every 100 ms, autoregressively [ZH-SONIC 5:07, 5:17, 5:20, 5:31].
- The proposed architecture is layered. A VLA such as GR00T is the "brain" (System 2) for perception and reasoning. SONIC is the "cerebellum" (System 1) for fast, robust whole-body control, and the data it gathers can be fed back to train the brain [ZH-SONIC 10:33, 10:37, 10:45, 10:56].
- Holding or carrying a load while reaching: not covered.

## Disturbances

- The planner's fast replanning is said to keep the robot robust in complex real environments, but no specific disturbance is tested [ZH-SONIC 5:35, 5:39].
- Pushes, slips, uneven ground, payloads, and how disturbances are sensed: not covered.

## Recovery

- Getting up is named only as an example of a motion that used to need its own hand-crafted reward [ZH-SONIC 1:26]. The video does not say whether SONIC itself recovers from falls.
- Recovery stepping, falling safely and standing up: not covered.

## Engineering failures and how they were resolved

- **Reward engineering does not scale.** Each motion needed its own reward, and rewards for different motions conflicted as more were added [ZH-SONIC 1:22, 1:34]. Fix: make tracking human motion-capture frames the single training task, with no hand-designed reward [ZH-SONIC 1:52, 2:14].
- **Controllers were too small.** Typical humanoid controllers have a few million parameters and train on one GPU for a few days [ZH-SONIC 0:56, 1:00]. Fix: 42M parameters, more than 100M frames (700 hours of high-quality data), and 128 GPUs for about 32,000 GPU-hours [ZH-SONIC 3:16, 3:22, 3:31]. Loss fell steadily as data, model size and compute grew [ZH-SONIC 5:48, 5:53].
- **Earlier trackers fail on unseen motions.** One baseline (probably Any2Track) succeeds about 58% of the time and BeyondMimic 94.3%, against 99.6% for SONIC [ZH-SONIC 6:27, 6:36, 6:40].
- **Sim-to-real gap.** Tracking error was 40.9 mm in simulation and 42.7 mm on the real robot, and 50 hard trajectories, including jumps and dance, transferred zero-shot without a failure [ZH-SONIC 7:12, 7:24, 7:27]. The video does not say what made the gap this small.
- **Retargeting overhead.** Mapping each input source to the robot used to need its own retargeting step. Fix: a shared token space, so human video becomes joint commands directly [ZH-SONIC 4:52, 9:19, 9:22].

## What this community emphasises

This rests on one secondary commentary, so it is weak. The source frames balance as something that emerges from scale and data, not as something modelled, and it uses no control-theory vocabulary. It repeatedly uses the "brain and cerebellum" (大脑/小脑) picture of a high-level VLA over a low-level instinctive controller [ZH-SONIC 4:23, 10:45, 11:35]. That framing is common in Chinese embodied-AI (具身智能) writing and less usual in English material. It also emphasises industry adoption, such as inspection and rescue [ZH-SONIC 8:53]. The one quote: "the humanoid robot control field is still in the small-workshop era" [ZH-SONIC 0:40].

## Videos

| Code | Speaker or channel | Title | URL | Length | Source type |
|---|---|---|---|---|---|
| ZH-SONIC | Agent 创世纪 | NVIDIA SONIC发布：用1亿帧数据重塑人形机器人 (NVIDIA SONIC: whole-body control from 100 million frames) | https://youtu.be/b_2VpxCqsMw | about 11:50 | Commentary (summary of NVIDIA's paper, promotional tone) |
| ZH-CURR | 机器之心 (Synced) | 2.1 万小时人类数据训练，人形机器人开始学会"边走边干活" (Curr-0: 21,000 hours of human data, working while walking) | https://youtu.be/5r54n61Uhl4 | not recorded | No speech, music only. Not translated; Whisper output was hallucinated names |

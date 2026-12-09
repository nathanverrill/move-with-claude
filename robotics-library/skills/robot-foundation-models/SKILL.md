---
# Provenance, kept out of what the model reads: distilled from the transcripts of 5 YouTube videos by Cheng Chi, Russ Tedrake (MIT/TRI) and Jim Fan (NVIDIA) (December 2026); paraphrased, sources in the research notes.
name: robot-foundation-models
description: What diffusion policies, action-chunking transformers, large behavior models (multitask language-conditioned policies) and vision-language-action models are; how to build, train and fine-tune them; the data sources (teleop, handheld devices, simulation, human and internet video) and their trade-offs; multitask transfer; when to fine-tune a pretrained policy versus train your own; and how a task-level LLM agent can supervise such a policy. Use when choosing or training a learned visuomotor policy, planning data collection, fine-tuning an open model (LeRobot, GR00T, Octo-style), debugging a policy that hesitates, averages or drifts, or wiring an LLM agent on top of learned skills, in MuJoCo or on hardware.
research:
  - research/robot-learning-research.md
---

# Robot foundation models

A learned visuomotor policy maps camera images plus proprioception to a short *sequence* of future actions. Everything below is about choosing that policy, feeding it data, and using it inside a larger system. Whatever the training recipe, a policy representation that is too weak caps the result; with a strong one, plain behaviour cloning goes a long way.

## The model families

| Family | What it is | Use it when |
|---|---|---|
| Diffusion policy | Denoises a chunk of actions from noise, conditioned on images and robot state. Captures several valid ways of doing a task. Stable to train. | One task, 50 to 300 demos, several demonstrators, any action dimension. |
| ACT (action-chunking transformer) | Conditional VAE that outputs an action chunk. | Very little data from one demonstrator: converges faster. Averages more as data gets varied. |
| Flow-matching policies | Same idea as diffusion with a different generative head. | Interchangeable with diffusion; pick by inference speed. |
| Large behavior model (LBM) | Diffusion-style policy scaled to hundreds of tasks, with a language encoder (e.g. CLIP vision + CLIP text + DiT head). | You have, or can download, many tasks of data and want a base to fine-tune. Steers by language only moderately well. |
| Vision-language-action model (VLA) | Any policy built on a pretrained vision-language model (e.g. GR00T N1, RT-2-style, pi-style). | You need better instruction following and semantic generalisation. |
| Video / world model base | Video-prediction model trained on robot and internet video, used as representation, data generator or evaluator. | Research frontier; check generated motions are physically feasible. |

Rules that hold across all of them:

1. **Predict action chunks, not single steps.** Single-step policies do much worse, for reasons not fully understood. A working hypothesis: predicting future actions forces the network to learn task-relevant dynamics.
2. **Use a generative head when actions can be multimodal.** Regression with an L2 loss averages two valid paths into an invalid one. Per-dimension binned actions create phantom modes (combinations never in the data), worst in rotation. Above about three action dimensions, prefer a generative model.
3. **The generative family matters less than getting chunks and multimodality right.** Do not spend weeks on diffusion versus flow; spend them on data and normalisation.

## Building a policy: the settings that matter

**Inputs.** Encode each camera separately into a vector, concatenate with joint positions and velocities (and any other low-dimensional signals). High-dimensional extra sensors (audio, tactile images) need their own encoder. Typical bimanual setup: scene cameras plus one or two wrist cameras per arm. Keep observation history short.

**Vision encoder.** Fine-tune a pretrained encoder (CLIP-style ViT) rather than freezing it; frozen pretrained features did worse than training from scratch, fine-tuned ones did better than both. Pretrained encoders also give most of the lighting robustness. Share one encoder across cameras when scaling up.

**Action space.**
- End-effector pose: lets you swap robots, needs a good IK. Joint space: no IK, no singularity surprises, tied to one robot. If implemented well, absolute versus delta end-effector perform about the same.
- Best measured choice: a *relative trajectory*: every step of the chunk expressed relative to the pose at the start of the chunk (not step-to-step deltas, which drift). It removes the need for a global frame, which is what makes handheld-gripper data usable.
- Use the 6D rotation representation, not quaternions or Euler angles.

**Normalisation.** With relative chunks, compute normalisation statistics separately for each future step of the chunk, and clip properly. This one detail moved results by about 20 points; normalisation overall mattered more than the choice of generative model.

**Chunk timing.**
- Predict 16 to 32 steps covering about 1 to 1.6 s.
- Execute only a prefix open loop, then re-infer: about half the chunk, or 0.25 to 0.5 s for human-demonstrated data (close to human visual reaction time, ~300 ms).
- Running inference *less* often than possible improved results (2 Hz on a model capable of 20 Hz). Tune the executed length per task; sources give no rule for data not made by humans.
- Infer the next chunk while the robot executes the current one so it never stops.

**Inference speed.** If too slow: shrink the model (3 to 4×), swap DDPM 100 steps for DDIM about 10 steps (about 10×); together about 40× to 0.05 to 0.1 s per inference. Beyond that: warm starts, keeping context alive, quantisation.

**Training.** Fix hyperparameters and epoch count once and reuse them for every new skill. Validation action-MSE does not predict closed-loop success, and the last checkpoint is not always best: choose checkpoints by rollouts (see evaluating-robot-policies). Diffusion training takes hours; plan overnight runs.

**What sits underneath.** The policy commands end-effector targets at roughly 10 Hz while inferring about once a second; a model-based low-level controller (differential IK or operational-space control over joint impedance) runs fast, enforces table and self-collision constraints, handles joint limits and singularities, and is the safety case. Invest in its latency and in system identification. In MuJoCo, do the same: the policy sets targets, a controller (e.g. mink differential IK plus position or impedance actuators) tracks them.

## Data sources and their trade-offs

| Source | Strength | Weakness |
|---|---|---|
| Teleop on your robot | Exact embodiment, action labels, precious. | Slow: at most 24 h per robot per day, far less in practice. |
| Handheld devices (UMI-style gripper with fisheye camera and IMU) | No robot needed; collect anywhere; scales to many people. | No force signal; poses come from SLAM; needs matched observation and relative actions to transfer. |
| Cross-embodiment robot datasets (Open X-Embodiment, DROID) | Action-labelled, diverse tasks or environments. | Other robots and cameras; batch-balance them down so they don't swamp your data. |
| Simulation | Parallel and cheap; RL at ~10,000 environments per GPU; one demo multiplied over generated scenes and motion variations. | Sim-to-real gap; diversity of scenes, not physics fidelity, is now the bottleneck. |
| Human video, internet video | Enormous; teaches what matters in a scene. | No action labels; transfers through a shared representation, not directly. |

Guidance:
- Start every embodiment with a base of its own robot data; other sources add common sense on top.
- Simulation data does not have to be perfect to help; use generated assets, generated layouts and real-to-sim scans for diversity. Keep a separate, carefully tuned sim for evaluation.
- Clumsy demos still help: watching any robot open a door shows which features matter.
- Mix datasets only after matching observation spaces (lens, field of view, camera placement).

## Collecting demonstrations

- **Ask for recoveries.** Tell demonstrators: if you fail, keep going. Recoveries are the most valuable data. Good demonstrators anticipate how the robot will fail and show the recovery on purpose. This still matters with a pretrained model.
- **Let the demonstrator see only what the robot sees** when the robot's sensing is limited; otherwise demos contain actions the policy cannot justify.
- **Give force feedback** (haptic teleop) for tasks with kinematic constraints such as cranks.
- **Batch DAgger.** Train, roll out, collect a handful of demos recovering from the failures you saw, retrain. About two rounds usually suffices. For online correction use human-gated interventions (HG-DAgger).
- **Keep most failures in the data**; remove only egregious episodes (camera knocked off). There is no established way to learn from negative examples yet.
- **Run collection as an operation about people.** State clearly what you want and why, or collectors optimise the wrong thing; pay them; give detailed instructions to over-sample the cases you care about. One owner can manage about 200 collectors with a chat channel and a spreadsheet.
- **Make data traceable.** Serial-number each collection device, log its calibration and QA, and attach device, operator and calibration to every episode so you can filter bad sources in the data loader.

Single-task budgets the sources report: 50 to 100 demos for a simple skill, about 150 for 80% success on a first skill, 200 as a standard, 300 for harder bimanual skills. A long-horizon bimanual task reached about 70% success. These are task dependent.

## Multitask transfer and pretrained versus your own

What pretraining on hundreds of tasks buys, measured with blind A/B tests:
- **Data efficiency:** fine-tuning a pretrained LBM on a new task reached single-task performance with a fraction of the demos (around 15% under distribution shift, by one report).
- **Robustness:** better under lighting, background, camera and physics changes, and on a workcell it was never trained on.
- **Better rollouts:** fewer pauses, further into long tasks, persistent retries. Even when it fails, it is still visibly trying to manipulate.
- **Not always better:** on some seen tasks the multitask model was worse, often because of weak language steering (it did a more common task from the mix instead).

Decide like this:

| Situation | Do this |
|---|---|
| One narrow task, fixed scene, ~100 to 200 demos possible | Train a single-task diffusion policy (LeRobot has a good implementation). |
| New task, few demos, an open pretrained model fits your robot and cameras | Fine-tune the pretrained model; a couple of GPUs suffice. |
| Must follow varied language instructions | Use a VLA base rather than a plain LBM. |
| Task needs 99.9% reliability | Learned policies are not there yet; use model-based control or a constrained task, or keep a human in the loop. |
| Combinatorial reasoning, counting beyond the training range, motions never demonstrated | The policy will not extrapolate; handle this at the task level. |
| Good physics model available (rigid, known objects) | Model-based planning and control may be simpler; imitation pays off where models are hard (deformables, food, cloth). |
| Locomotion or whole-body balance | Train with massively parallel RL in sim with domain randomisation, not imitation. |

Treat pretraining's goal as getting a few per cent success on any task, so that RL post-training or more demos can amplify it. A generalist is like an early chatbot: often wrong, always plausible. Pick applications that tolerate failure.

## Supervising a policy with a task-level LLM agent

The sources say little about this directly; the guidance below combines what they observe about policy behaviour with a task-level agent's role.

- **Give the agent skills, not joints.** Expose each trained policy (or each language instruction to an LBM or VLA) as a tool with a bounded duration. The agent chooses what to do; the policy does the motion; the low-level controller keeps it safe. Never let the agent or policy bypass that controller.
- **Verify the instructed task happened.** Language steering is imperfect: a policy may do a more familiar task (picking the orange when asked for the banana). Check the outcome with a camera image or state query after each skill, against a success rubric written before the run.
- **Watch for out-of-distribution behaviour.** A diffusion policy out of its depth hesitates and jumps between modes instead of moving decisively. Detect this (oscillating or low-progress end-effector motion over a few chunks) and have the agent stop, reset the scene or choose another skill.
- **Decompose beyond the convex hull.** Counting, ordering and novel combinations belong to the agent; ask the policy only for motions it has seen.
- **Bound retries.** Pretrained policies retry persistently, sometimes until stuck. Give each skill call a time or attempt limit, then escalate.
- **Turn failures into data.** Log every skill call with its observations and outcome (e.g. in Rerun or a LeRobot dataset); failures seen in supervision become the next batch-DAgger round.

## Failure modes and diagnosis

| Symptom | Likely cause | Fix |
|---|---|---|
| Drives between two valid paths, into the obstacle | Regression or unimodal head averaging modes | Generative head (diffusion, flow) and action chunks. |
| Jittery, inconsistent motion | Single-step actions or re-inferring every step | Predict chunks, execute a prefix, infer asynchronously. |
| Hesitates, oscillates, never commits | Out of distribution | Add demos in that region, or hand back to the task agent. |
| Strange rotations | Per-dimension binned rotations, quaternion or Euler targets | 6D rotation, generative head. |
| Works in morning demo, fails later or with another demonstrator | Brittle low-capacity model, single-demonstrator data | Higher-capacity generative policy, more demonstrators, recovery demos. |
| Great in sim, fails on robot | Sim gap: too-clean encoder signals, wrist-camera reliance, exploited physics glitches | Add sensor noise, randomise cameras and physics, compare sim and real trajectories with identical commands. |
| Does a different task than asked | Weak language conditioning, imbalanced pretraining mix | VLA base, rebalance data, verify outcomes at the task level. |
| Large unexplained score jumps between runs | Normalisation, seeds, evaluation noise | Per-step normalisation; evaluate with enough blind trials before believing it. |
| Drops a step late in a long task (sheathing the knife) | Rare final-stage data | More demos and recoveries for that stage; measure task completion by stage. |

## Tools

LeRobot (diffusion policy, ACT, datasets, fine-tuning), MuJoCo and MuJoCo XLA (fast parallel simulation), Isaac Lab and Isaac Sim (parallel RL), Drake (slower, high-fidelity contact for evaluation), RoboCasa (generated simulated kitchens), Open X-Embodiment and DROID (cross-embodiment data), GR00T N1 and Octo (open generalist policies), UMI (handheld data collection), Rerun (inspecting observations and actions frame by frame).

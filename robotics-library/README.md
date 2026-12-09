# Robotics library

A Claude Code plugin, `robotics`: agents and skills for building robots and embodied AI. It is distilled from what leading robot makers and researchers teach in their YouTube videos. It stands alone, sharing nothing with the rest of the repository, so any project can install it.

## Agents

| Agent | For |
|---|---|
| `robot-builder` | Mechanisms, actuators, structure, electronics bring-up, ros2_control |
| `robot-learning-engineer` | Teleoperation, datasets, imitation learning, VLAs, with LeRobot |
| `sim-engineer` | Robot models, MuJoCo and Isaac Lab, RL, sim-to-real |
| `embodied-experimenter` | Designing, running and judging embodied-AI experiments |

## Skills

| Skill | Covers | Distilled from |
|---|---|---|
| `actuators-and-mechanisms` | QDD, cycloidal, planetary and capstan drives, servos, compliance, testing a joint, mapping it to a simulator | Aaed Musa, James Bruton |
| `build-test-iterate` | The maker's loop: measurable success, riskiest part first, cheap tests, diagnosis, when to change approach | Stuff Made Here, James Bruton, Skyentific |
| `teleop-data-collection` | Leader/follower and handheld teleoperation, cameras, episodes, how many demonstrations, dataset checks | LeRobot community, ALOHA, UMI |
| `imitation-learning` | ACT, Diffusion Policy, SmolVLA, GR00T, pi0 with LeRobot: choosing, training, deploying, failure modes | LeRobot community, ALOHA, UMI |
| `robot-foundation-models` | Diffusion policies, large behavior models, VLAs, data strategy, fine-tuning, supervision by a task-level agent | Cheng Chi, Russ Tedrake (MIT/TRI), Jim Fan (NVIDIA) |
| `evaluating-robot-policies` | Success rubrics, trial counts, blind randomised A/B, confidence intervals, sim versus real | Russ Tedrake, Cheng Chi, K-Scale Labs |
| `sim-to-real` | Building and settling a sim model, RL setup, randomization, the usual gaps | Skyentific, Isaac Lab community |
| `ros2-control` | Hardware interfaces, controller manager, URDF tags, safe bring-up | Articulated Robotics |

## Install

Load it for a session, from any project:

```
claude --plugin-dir /path/to/robotics-library
```

The agents call the skills by their plugin names, such as `robotics:imitation-learning`.

## How it was made

1. `research/videos.tsv` lists the videos.
2. `research/fetch.py` fetches their transcripts into `out/`, which is not kept in git (copyright).
3. Research agents briefed by `research/BRIEF.md` wrote the paraphrased, cited notes in `research/`, one file per theme, and a first draft of each skill.

The skills give a number only where a source does. Where the videos said nothing on a topic, a skill says so, and its notes flag the gap:
- `sim-to-real` has thin sources on domain randomization and actuator modelling.
- No source covers a language model supervising a policy.

**Videos with no captions,** which most Chinese makers' videos lack, go through `research/transcribe.py`:
1. yt-dlp downloads the audio only.
2. Whisper, as faster-whisper's `medium` model on the CPU, transcribes it in its own language.
3. Claude translates the transcript into English, correcting obvious mishearings from context.

As a test, this was done for one Mandarin lesson, MorvanZhou's on adding RL to a robot arm (`MF-RL4`). It took 9 minutes of audio about 6 minutes on an M1 Pro, and its finding is now in `sim-to-real`.

**The other Chinese makers and labs are not yet included.** These are Peng Zhihui (AgiBot), Wang He (Galbot), Unitree, and Chinese LeRobot channels. They are listed in `research/videos.tsv`.

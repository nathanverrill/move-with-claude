---
# Provenance, kept out of what the model reads: distilled from the transcripts of 7 YouTube videos by the LeRobot community, the ALOHA project (Stanford) and a seminar on UMI (Stanford/Columbia) (December 2026); paraphrased, sources in the research notes.
name: imitation-learning
description: How to train, evaluate and deploy imitation-learning policies for robot arms with LeRobot. Covers ACT, Diffusion Policy and pretrained vision-language-action models such as SmolVLA, GR00T and pi0; choosing a policy; key hyperparameters (chunk size, executed action steps, temporal ensembling, KL weight, batch size, training steps, augmentation); compute for training and inference; validation; evaluation on the robot or in simulation; and common failure modes with their fixes. Use when choosing a policy for a manipulation task, setting up a LeRobot training run, deciding how many steps to train, reading loss curves, deploying a checkpoint to a real or MuJoCo arm, or diagnosing why a trained policy fails, jitters, freezes or doesn't generalise.
research:
  - research/teleop-and-imitation.md
---

# Imitation learning: train, deploy, debug

Behaviour cloning trains a network to predict what the demonstrator did next, given what the robot sees and feels. Most failures trace back to the data (see the teleop-data-collection skill). The rest come from the policy choice, the chunking settings or a mismatch between training and deployment.

## 1. Choose the policy

| Policy | Strengths | Weaknesses | Pick it when |
|---|---|---|---|
| ACT (action chunking with transformers) | Small (about 80M parameters), trains from scratch, learns from about 50 demos, fast enough on a CPU-only PC; good at fine, precise, fixed-setup skills | Barely generalises beyond its data; averages several ways of doing a task; one task per model | First policy, single task, controlled scene, little data, weak hardware |
| Diffusion Policy | Represents several modes (several valid ways) rather than averaging them; used with handheld-gripper data (UMI) across several arms | Heavier sampling at inference; the sources give no numbers for small-arm setups | Demos really differ in style, or ACT averaging causes collisions |
| VQ-BeT, other LeRobot policies | Alternatives built into the library | Little practical guidance in the sources | Comparing against benchmarks |
| Pretrained VLA, fine-tuned (SmolVLA, GR00T N1/N1.5, pi0/pi0.5) | Pretrained on many robots and tasks; language-conditioned; expected to generalise more | Need more task data than ACT to fine-tune well (30 bimanual episodes failed; 50-100 suggested); large (pi0-class is over 3B parameters, about 40x ACT); may expect specific camera views; may be pretrained mostly on single-arm data | Several tasks, language instructions, varied scenes, and enough data and GPU |

Before choosing, apply the **snapshot test**. A chunking policy with one observation step sees only the current joint positions and one frame per camera, then runs a chunk without looking. If the right next move can't be read from that snapshot (a path that crosses itself, a phase that isn't visible), no amount of training fixes it. Make the phase visible, or pick a policy that takes observation history.

Develop and compare policies in simulation first when you can. LeRobot ships gym environments (PushT, ALOHA sim insertion and transfer) with human datasets, logs evaluation success and rollout videos, and gives reproducible numbers. In MuJoCo, wrap your own scene in the same gym interface and use the same camera names, image sizes, joint order and control rate as the real robot.

## 2. Why chunking, and the knobs that control it

A single-step policy makes a small error, lands in a state it never saw, makes a bigger error, and drifts away. Predicting a chunk of future actions at once shortens the effective horizon and smooths the motion. ACT also has a style latent (a conditional VAE). During training an encoder sees the future actions and summarises their style. At test time the encoder is dropped and the latent is set to zero.

| Setting | What it does | Guidance from sources |
|---|---|---|
| `chunk_size` | Actions predicted per inference | Default 50 (about 1.7 s at 30 fps); up to about 100 is reasonable; longer means slower inference and more drift at the far end; ALOHA used a fixed chunk of about 90 on episodes of 600-1000 steps |
| `n_action_steps` | Actions executed before predicting again | Inference only. Executing the whole chunk is the simplest, but the robot runs blind for that long. Executing only the first 10-15 of 50 (about 0.5 s) reacts faster and avoids the inaccurate tail of the chunk |
| `n_obs_steps` | Frames of history | 1 for ACT in LeRobot |
| Temporal ensembling coefficient | Predict every step and blend overlapping chunks, newer ones weighted more | One trial (coefficient 0.01) made grasps less reliable than partial-chunk execution. Test, don't assume; needs fast inference |
| `kl_weight` | How much the style latent is penalised | Paper value 10. With little data and one style, the KL loss goes to zero and the value doesn't matter. If the data has real styles and the active latent dimensions collapse to zero, lower it |
| `dropout`, optimizer settings | Regularisation, learning rate | Leave the defaults |

## 3. Training steps, batch size and validation

- **Batch size:** small datasets (a handful of episodes) about 4; about 200 episodes, 16-32. Lower it if you run out of GPU memory.
- **Steps:** start from total frames × 5-10 epochs ÷ batch size. Total frames = episodes × seconds per episode × fps (30 s at 30 fps is 900 frames). LeRobot's ACT default is 100k steps. Sources report that about 50 episodes needs at least about 25k steps, and that runs which used too few steps performed badly. Raising the step count by an order of magnitude helped others.
- **Stop on validation loss, not training loss.** Hold out about 10% of episodes, capped at about 32 episodes so evaluation stays fast. Log validation loss, and stop when it plateaus or rises. Stock LeRobot may not split for you; split the dataset by episode yourself. In one 16-episode run, training loss kept falling while validation flattened around 4-6k of 10k steps (training loss about 0.11 against about 0.35 validation). That gap shows how little the model generalises.
- **Read the curves:**
  - the L1 (action reconstruction) loss is the one that says predictions match the demos;
  - total loss adds the KL term;
  - the KL near zero means there is no style to capture, which is fine for one-style data;
  - gradient norm should settle near 1.
- **Image augmentation** (colour or brightness jitter, small crops) makes the policy robust to lighting, but only with 100+ episodes. On a small dataset the policy fits the jittered images, doesn't recognise real frames, and sits still.
- Log to Weights & Biases (built into LeRobot's training script). It uploads model files by default, which fills free storage; delete old runs or turn that off.

## 4. Compute

| Job | Reported cost or time |
|---|---|
| ACT training on CPU | 2 weeks to 2 months: don't |
| ACT on a Mac (MPS) | About 5-10 minutes per 1000 steps: fine for smoke tests |
| ACT, 100k steps on an A100 (Colab) | A little over 2 hours, about $2 |
| ACT, 30k steps on an H100 | About 30 minutes |
| ACT on Hugging Face Jobs | About 30 minutes, under $1 |
| SmolVLA fine-tune on Hugging Face Jobs | About 1.5 hours, about $2 |
| ACT inference on a $300 four-core mini PC | Under 1 s per chunk (a visible pause each chunk) |
| ACT and SmolVLA inference on a MacBook Air M3 | Worked |
| pi0-class (3B+) inference on a small PC | Impractical |

The sources give no GPU memory figures. Check them for your batch size.

Cloud run hygiene:
- Install the same LeRobot version as on the robot machine.
- Check `torch.cuda.is_available()`.
- Log in to the Hugging Face Hub so the checkpoint uploads, and to Weights & Biases.
- Keep checkpoint saving on, or there is nothing to upload.
- Delete the output directory before rerunning a job name; LeRobot refuses to overwrite.
- Pin dependency versions (huggingface_hub and datasets mismatches have broken runs).
- On Colab without a paid plan, a sleeping tab kills the run.
- Test the notebook on a CPU instance before paying for a GPU.

## 5. Deploy and evaluate on the robot

1. **Match the setup.** Use the same calibration IDs, camera indices and names, resolution, fps and control rate as in training. Restore camera poses exactly.
2. **Reproduce a training episode first.** Replay a recorded episode to see where the object was, put it there, and run the policy. It must succeed here. If it fails on a training scenario, the problem is setup or config, not generalisation.
3. **Step outward.** Move the object a little at a time toward and beyond the edge of the training distribution, and record where success drops.
4. **Count trials.** Several runs per condition, with the whole-task success rate and the stage where each failure happened (pick, transfer, place).
5. **Try the inference knobs before retraining:** `n_action_steps` (shorter reacts faster), ensembling on or off.
6. **Feed failures back into data:** add episodes where it fails, recovery episodes for states it gets stuck in, and idle episodes if it twitches when there is nothing to do.
7. **Repeat:** collect, train, evaluate, fix. Improvement comes from cycles, not one big run.

Understand what "recovery" means for ACT. When it misses and tries again, it isn't reasoning; the scene simply looks like an earlier frame of the demos. If a state was never seen (an object knocked over, an object behind the fingers), there is no recovery.

For handheld-collected data or arms with noticeable delay:
- Command actions ahead to cover the arm's and gripper's execution latency.
- Align observation timestamps for sensor latency, as in training.
- Represent actions as end-effector pose relative to the chunk start (absolute pose breaks when the scene moves; deltas drift).

## 6. Failure modes and fixes

| Symptom | Likely cause | Fix |
|---|---|---|
| Works only at the exact trained positions | ACT memorised a narrow dataset | More episodes spread over the workspace, about 10 per region; or a pretrained VLA with enough data |
| Fails even on a replayed training scenario | Config or setup mismatch (camera index, resolution, calibration, wrong checkpoint) | Diff the training and deployment configs; recalibrate; check camera feeds |
| Misses grasps by a consistent offset | A camera moved | Restore the pose; mount rigidly; or train with camera variation |
| Freezes mid-task | Demonstrator paused longer than the chunk horizon | Re-record without pauses; longer chunk |
| Sits still from the start | Idle starts in the demos, augmentation on a tiny dataset, or a scene far out of distribution | Trim the starts; turn augmentation off; match the scene |
| Drives through obstacles or between two options | Mode averaging | One style in the demos; check the KL settings; or Diffusion Policy |
| Jerks at every chunk boundary | Running the whole chunk blind, then a fresh chunk | Execute fewer steps per chunk; test ensembling |
| Rapid, jumpy motion from a fine-tuned VLA | Too little fine-tuning data | Collect 50-100+ episodes; check the camera views match what the model expects |
| VLA ignores colour words | Monochrome or wrong camera stream | Colour cameras, correctly named |
| Pauses each chunk | Slow inference on weak hardware | Fewer or smaller cameras; GPU; accept it for slow tasks |
| Teleop or inference jitter even with a good policy | Low-level position gain, or the computer overloaded by camera display | Tune the follower's P gain; turn off live visualisation |
| Twitches toward the task with nothing to do | Start state always followed by reaching in the demos | Add idle demonstrations |
| Good training loss, poor robot behaviour | Overfitting | Watch validation loss; stop earlier; more varied data |

## 7. Checklist for a new task

- [ ] The task passes the snapshot test, or the chosen policy takes history.
- [ ] The policy matches data size and hardware: ACT for a small single task; a VLA only with enough episodes and a GPU.
- [ ] Dataset checked (replayed, videos watched, bad episodes deleted), with total frames counted.
- [ ] Steps from frames × epochs ÷ batch; validation split by episode; augmentation off below 100 episodes.
- [ ] Chunk size and executed action steps chosen on purpose; ensembling tested, not assumed.
- [ ] Deployment config identical to training; training scenario reproduced and passed first.
- [ ] Success measured over repeated trials per condition; failures turned into new data.

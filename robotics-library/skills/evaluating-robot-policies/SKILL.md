---
# Provenance, kept out of what the model reads: distilled from the transcripts of 4 YouTube videos by Russ Tedrake (MIT/TRI), Cheng Chi and K-Scale Labs (December 2026); paraphrased, sources in the research notes.
name: evaluating-robot-policies
description: Designing fair, statistically sound evaluations of robot behaviour in simulation and on hardware - success rubrics, task-completion stages, number of trials, blind randomised A/B testing, controlling and varying initial conditions, confidence intervals and sequential tests, checkpoint selection, simulation as a surrogate for real, and reporting failures honestly. Use when comparing two policies, checkpoints, controllers, datasets or prompts; when deciding how many rollouts to run; when claiming one method beats another; when building a sim evaluation suite or leaderboard in MuJoCo, Isaac Lab or Drake; or when writing up robot results.
research:
  - research/robot-learning-research.md
---

# Evaluating robot policies

Robot results are noisy, expensive and easy to fool yourself with. The aim of an evaluation is to learn which of two things is better, with a known error rate, not to produce an impressive number. Assume you are biased toward your own method and design the test so that bias cannot leak in.

## 1. Decide before you run

Write these down first, and do not change them after seeing results:
- **The hypothesis** (e.g. "policy B succeeds more often than A on these tasks").
- **The success rubric**, concrete enough that two people agree. Ambiguous outcomes (is this salad done?) get three answers from three people, and the person who made the demos always says yes.
- **The stages of the task** for a completion score (grasped, moved, placed, released, tidied).
- **Secondary measures** to record every rollout: pauses, jitter, wrong task attempted, interventions, time to finish, collisions.
- **The number of rollouts**, or the sequential stopping rule (section 4).
- **The initial-condition distribution** and the out-of-distribution variations.
- **The tasks.** Task choice changes the conclusion: results vary a lot between tasks. Choose the task set before testing and report all of it.

## 2. Run fair comparisons

- **Blind.** The person resetting the scene and scoring must not know which policy is running.
- **Randomised.** Pick the policy at random on every rollout, interleaving A and B in the same session. Do not run all of A in the morning and all of B after lunch.
- **Re-run the baseline every time.** Yesterday's numbers are stale: lighting, wear, calibration and objects drift. Never compare against an old score on hardware.
- **Give every advantage to the baseline.** If you find a bug or improvement that would help the baseline, fix it and re-run. One that only helps your method may be left out. Then a win means something.
- **Compare like with like:** same demos (count and content), same training budget, same hyperparameter policy, same low-level controller.
- **Write one interface between methods and tasks** so M methods on N tasks costs M + N pieces of glue, not M × N. Then compare broadly before trying to improve anything.

## 3. Control and vary initial conditions

- **Controlled:** make the starting scene reproducible. One effective tool: overlay a picture of the target layout on the live camera so the evaluator snaps objects into place. It slows evaluation and is worth it. In simulation, seed the reset distribution and save the seeds.
- **Varied on purpose:** out-of-distribution tests change lighting, backgrounds, camera poses (even every rollout), object instances and physics parameters (friction, mass, damping). A single combined shift test is cheaper than one test per axis; per-axis tests tell you more about causes.
- **Different hardware:** test on a second robot or workcell if you have one. Policies trained on one station often fail on another.
- **Aim for the informative middle.** Set difficulty so success rates sit roughly between 20% and 80%. At 0% or 100% two policies look the same and you learn nothing. Hard conditions are a feature; a low absolute score that separates methods is a good result.
- **Stress test:** look actively for the conditions that break the policy rather than averaging over easy ones.

## 4. Number of trials and statistics

Each rollout is a Bernoulli trial. The variance of the estimated success rate is p(1 - p)/n, worst at p = 0.5.

| Rollouts per policy per task | What you can claim |
|---|---|
| 10 | Almost nothing: the 95% interval can be about 60 points wide. |
| 20 | Only very large differences. |
| 50 | Budget used for real single-task comparisons; separates large gaps. |
| Hundreds (sim, or averaged over many tasks) | Differences of around 10 points. A 1-point difference is not claimable with current robot data. |

Practices:
- **Report 95% Clopper-Pearson intervals** for each success rate. Non-overlapping intervals are sufficient, not necessary, to say A beats B.
- **Do not p-hack.** Running more rollouts until intervals separate, then stopping, inflates false wins. If you want to stop early, use a sequential test designed in advance.
- **Bayesian view:** plot the posterior (Beta) over each success rate; probability that A > B can be informative even when intervals touch. Compact letter displays (same letter = cannot separate) summarise many policies.
- **Average over tasks** in multitask evaluations for tighter intervals, but also show per-task results (violin or dot plots), including the tasks where the new method loses.
- **Continuous metrics are not a free lunch.** Task completion has lower variance than binary success but the means are also closer, so it needed about as many rollouts to separate policies. Use it for insight into *where* policies fail, not to cut trial counts.
- **Claims are about checkpoints, not methods.** One training run of each architecture says one checkpoint beat another. Training randomness is large; to claim "flow beats diffusion" you need several training seeds per method. Say which you are claiming.
- **Many favourite changes vanish in the noise.** Expect it; keep re-testing before believing an improvement.

## 5. Choosing checkpoints

- Offline metrics (validation loss, action MSE on held-out demos) do not predict closed-loop success. Do not choose checkpoints by them.
- The last checkpoint is not reliably the best. Roll out several (e.g. at 80%, 90%, 100% of training) and pick by success, then evaluate the chosen one on fresh rollouts, not the ones used to choose it.
- Unstable training multiplies this cost: prefer methods and fixed hyperparameters that train reliably.

## 6. Simulation versus real evaluation

Simulation gives repeatability, unlimited rollouts and automation. Its numbers are from a slightly wrong distribution. Use it to rank, and real hardware to confirm.

**Build the eval simulator differently from the training simulator.**
- Training sim: maximum diversity (generated assets, scanned scenes, domain randomisation).
- Eval sim: a few hand-curated scenes with good visuals and tuned contact parameters, hardened so no policy can exploit a physics glitch; several tasks per scene so the policy must use the instruction; demos for each sim task collected the same way as real ones (e.g. ~200 by teleop) so sim performance tracks real.

**Target:** the *ordering* of policies in sim should predict the ordering on hardware. Individual rollouts will not match. Check this regularly by running the same pair of policies in both.

**Automate:** evaluate every saved checkpoint in sim automatically, post scores to a leaderboard with rollout videos, and actually watch the videos; that is where the explanations are.

**Known sim-to-real traps:**
- Sensors too clean in sim (no encoder noise, perfect cameras): the policy latches onto a signal that does not exist on the robot. Add realistic noise and latency.
- The policy relies on different inputs in sim than real (e.g. wrist camera over scene camera).
- RL or a policy exploits a simulator instability (flicking a plate into a rack). Fix the sim, re-run.
- Domain randomisation can hide fidelity problems in training, but in evaluation it hides the truth. Evaluate with calibrated parameters plus explicit shift tests.
- In-distribution sim results can make pretraining or a method look better than it is; include shifted conditions.

**Check the twin.** Send identical commands to the simulated and real robot, overlay joint and IMU traces, flag tracking errors, and correct gains, friction, armature and sensor models in the robot description. Keep one description file and one control API for sim and real so the same evaluation code runs in both.

Simulators: MuJoCo and Isaac Lab for fast, parallel evaluation; Drake when contact fidelity matters more than speed.

## 7. Reporting honestly

- **Report every task in the pre-chosen set**, including those where your method loses. Never drop a column because it hurts the average.
- **Investigate every surprise.** A task where the better model scores near zero is the most valuable result: watch the videos and find the cause (e.g. a multitask model always picking the more familiar object).
- **Show the worst rollout of each method**, not only the best. A curated success video is a demo, not evidence.
- **Show where policies fail:** a stage-by-stage failure plot (how many rollouts ended at each stage) shows early exits versus near misses.
- **State the conditions:** number of rollouts, the interval method, whether evaluators were blind, initial-condition protocol, what varied, which checkpoint, how many training seeds, sim or real.
- **Say when the evidence is weak.** Most robot comparisons today are statistically thin; say so rather than over-claim.
- **Note qualitative impressions separately.** Experienced operators often sense that one policy is better before the numbers show it. Record that as a hypothesis, then test it with rubrics (pauses, smoothness, completion).

## 8. Measuring robustness and recovery

- Count interventions, retries, and recoveries per rollout. Recovery labelling is still mostly manual: annotate a sample of videos, then automate.
- Distinguish two kinds of robustness: smooth rollouts that never get into trouble, and recoveries after something goes wrong. A better policy may win on either.
- Cap rollouts with a time limit; a persistent policy can retry until it wedges itself.

## 9. Beyond learned policies

The same rules apply when comparing anything that drives a robot: two controllers, two datasets, two prompts or models for a task-level agent, or two versions of a planner.
- An agent's own language model is stochastic too: treat each run as a trial, blind the scorer to the variant, and interleave variants at random.
- Score the physical outcome against the rubric, not the agent's own report of success.
- Fix the low-level stack (controller, policy checkpoints) while varying the agent, and the agent while varying the stack, so one change is tested at a time.

## Checklist before claiming a result

- [ ] Hypothesis, rubric, stages, task set and trial count written before running.
- [ ] Evaluator blind; policies interleaved at random; baseline re-run in the same session.
- [ ] Initial conditions reproducible; seeds saved; shift conditions defined.
- [ ] Success rates in the informative range, not all near 0 or 100%.
- [ ] Clopper-Pearson intervals or posteriors shown; no stop-when-significant.
- [ ] Checkpoint chosen by rollouts, then tested on fresh rollouts.
- [ ] Sim ranking checked against real at least for the final pair.
- [ ] All tasks reported, worst rollouts shown, failures explained.

## Logging

Record per rollout: policy and checkpoint id (hidden from the evaluator), seed or initial-condition id, success, stage reached, secondary measures, duration, interventions, and the full observation and action streams. Rerun is a good viewer for stepping through them frame by frame; a LeRobot dataset or plain Parquet files work for storage. Keep the evaluation logs: failures become training data.

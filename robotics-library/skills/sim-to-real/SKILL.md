---
# Provenance, kept out of what the model reads: distilled from the transcripts of 3 YouTube videos by Skyentific and the Isaac Lab community (December 2026; a fourth, by the Open Duck Mini community, had no usable speech); paraphrased, sources in the research notes. Sections on domain randomization, actuator modelling and sim-to-real gaps go beyond the transcripts and are general practice, with no numbers.
name: sim-to-real
description: Building a robot model for simulation (URDF/xacro, MJCF, USD; MuJoCo, Isaac Sim, Isaac Lab), settling its pose, gains and stability, setting up RL training (parallel environments, rewards, terminations, observations, actions, PPO), domain randomization, actuator modelling, checking a policy before it touches hardware, and the usual sim-to-real gaps. Use when writing or fixing a robot model, when a simulated robot shakes, sinks, explodes or will not track commands, when configuring or debugging a locomotion or manipulation RL task, when a trained policy works in sim but not on the robot, or when connecting a simulator to a real robot.
research:
  - research/sim-and-control.md
---

# Sim to real

A policy is only as good as the model it was trained on. Most sim-to-real failures come from a wrong model, a reward that teaches something you did not mean, or a gap the training never saw. Work in this order: model, settle, train, check in sim, check on the stand, then run on the ground.

## 1. Build the model

- **Simulate before you build hardware, if you can.** A quick model shows reach, joint limits, motor sizing and controller behaviour while they are still cheap to change.
- **Keep one source of truth.** Write the robot as xacro (or MJCF for MuJoCo) and generate everything else from it: the URDF, the MJCF, the USD. When the simulator shows a physical fix (centre of mass, mass, limits), put it back in the source and regenerate. Never hand-edit the generated file.
- **Start from a known-good model.** MuJoCo Menagerie (MuJoCo) and Isaac Lab's built-in assets are tuned models. Copy the nearest one and change it, rather than writing from scratch.
- **Follow the framework's naming.** When reusing a framework's task configs, name links and joints the way its built-in robots do (for Isaac Lab quadrupeds: `trunk`, then `<leg>_hip_joint`, `<leg>_thigh_joint`, `<leg>_calf_joint`, plus fixed foot links). Rewards and terminations look up bodies by name. A renamed foot silently breaks the feet-air-time reward.
- **A model that moves is not a model that is right.** A URDF where every joint moves can be written in days. Getting masses, inertias and centres of mass right takes far longer. Start with the approximate model, but list what is approximate, because those values are the first suspects when sim and hardware disagree. Prefer CAD-exported or weighed masses over guesses.
- **Check every joint visually** before any physics. Move each joint in a URDF viewer, MuJoCo's `simulate` viewer, or the Isaac Sim Physics Inspector. Check axis direction, sign, limits and zero position against the real robot.
- **Import settings.** Fix the base of an arm; leave a legged or mobile robot floating. Decide on purpose how mimic joints (parallel grippers) are handled: parse them or model them yourself. Check collision geometry separately from visual geometry, and keep collision shapes simple (capsules, boxes) where you can.
- **Train on the simulator's native format** (USD for Isaac Lab, MJCF for MuJoCo), produced from the source file.

## 2. Settle the model before training

Every check here costs minutes; skipping one can waste a whole training run.

1. **Spawn pose.** Set the default joint angles to a natural standing or home pose, and spawn the base just above the ground. The spawn state is the start state of every episode, so a bad one makes every episode start badly. (One custom quadruped used thigh −50°, calf 100° and a small hip angle; derive your own from the robot.)
2. **Drop test.** Let the robot fall from the spawn height with the joints holding the default pose. All feet should touch down at nearly the same time, and it should come to rest without bouncing, sliding or sinking.
3. **If it shakes or bounces,** lower joint stiffness and raise damping (one quadruped settled at stiffness 60, damping 1.5; values depend on the robot's mass and units). If it still tips, the centre of mass is probably wrong: fix it in the source file.
4. **Tracking test.** Drive each joint with a sinusoid, or a step, and plot commanded against observed position and velocity (the Isaac Sim Gain Tuner does this; in MuJoCo, log `qpos` against `ctrl`). Poor tracking usually means wrong torque limits or wrong link masses, or a commanded speed faster than the motor can deliver. Fix the model, not the command.
5. **Timestep check.** Run the same motion at half the physics timestep. If the behaviour changes noticeably, the original step is too large for the contact and gain settings.

### In MuJoCo specifically

- Load the model with `mujoco.MjModel.from_xml_path` and step it headless first. A model that compiles is not yet a model that behaves.
- Use `<position>` actuators with `kp` (and `kv` or joint `damping`) for position-controlled servos, and set `forcerange` or `ctrlrange` to the real torque and joint limits. Use `<motor>` only when the policy outputs torque.
- Give every body a mass and inertia. Use `inertiafromgeom` only as a stopgap, and record it as approximate.
- Set `armature` on geared joints; reflected rotor inertia matters for small, fast joints.
- Exclude contacts between neighbouring links that overlap at the joint (`<exclude>` or contype/conaffinity), or the robot will push itself apart.
- Inspect contacts, joint frames and centres of mass in the viewer's visualization toggles before blaming the controller.

### In Isaac Sim and Isaac Lab specifically

- Prefer standalone Python scripts (headless) for anything repeatable: they are the route meant for large-scale training. Use the GUI for scene setup and inspection.
- Import the URDF, inspect the articulation, tune gains, then save the robot as USD and point the articulation config at that USD.
- Put default joint positions and actuator stiffness and damping in the articulation config, mirroring a built-in robot's file.
- Isaac Sim needs a recent NVIDIA GPU with the recommended driver (a stated minimum was an RTX 3070-class card and 32 GB RAM). Check for platform warnings at launch (an IOMMU warning has been cleared by disabling IOMMU in the BIOS).

## 3. Set up RL training

Start from a shipped task for a similar robot (Isaac Lab's velocity-tracking locomotion task, MuJoCo Playground, or LeRobot's sim environments), copy its folder, and change only the robot config at first. Get the stock task training before you change rewards.

| Piece | What to decide | Notes |
|---|---|---|
| Parallel environments | Number of copies per GPU | Pass on the command line. Many environments give smoother gradients; the transcripts give no recommended count. |
| Observations | Base velocity, gravity direction, joint positions and velocities, last action, command | Only give the policy what the real robot can measure. Leave out terrain height scans for flat ground and for robots without a height sensor. |
| Actions | Usually joint position targets as offsets from the default pose, tracked by a PD loop | Match the PD gains and the control rate the real motor controller will use. |
| Rewards | Task term plus shaping and penalty terms | The weights set the gait. Change one weight at a time and watch the behaviour, not only the return. |
| Terminations | Timeout; contact force on the body above a threshold (a fall) | A termination that is too strict ends episodes before the robot can learn to recover. Ending an episode on first contact with the goal teaches a fling through it; to teach reaching and holding, end only after the goal has been held for a number of steps. |
| Action space | Discrete (Q-learning, DQN) or continuous (DDPG, PPO, SAC) | Joint commands for an arm are continuous; choose a method that handles continuous actions. |
| Algorithm | PPO (RSL-RL, skrl, Stable-Baselines3) | Leave the stock PPO hyperparameters alone until reward and model are right. |
| Networks | Actor and critic, usually a few hidden layers each | Stochastic Gaussian actor (mean plus log std) for exploration; deterministic critic. Deploy the mean action. |

- **Expect a long time on the floor.** A quadruped falls at once early in training and walks acceptably only after tens of thousands of iterations. Judge progress by the curves, not the first minutes.
- **Monitor in TensorBoard (or Weights & Biases):** mean reward, episode length, each reward term separately, and action standard deviation. Episode length rising toward the timeout means the robot has stopped falling. A collapsing action std early on means exploration has died.
- **Watch the policy** (`play.py` in Isaac Lab, a viewer render in MuJoCo) at checkpoints. Reward hacking shows up on screen long before it shows in the numbers: shuffling, knee-walking, vibrating feet.

### Before each training run

- [ ] Stock task trains with your robot swapped in, before any reward edits.
- [ ] Body names used by rewards, terminations and contact sensors exist in the model.
- [ ] Observations contain nothing the real robot cannot measure.
- [ ] Action scale, default pose and PD gains match the deployment code.
- [ ] Control rate (decimation of the physics step) matches the real controller.
- [ ] A short run shows episode length rising; then launch the long run.
- [ ] Config, git commit and seed are saved next to the checkpoints.

## 4. Domain randomization and actuator modelling

The transcripts give no ranges here. Pick ranges from measurements of your own robot, and widen them only as far as the policy can still learn.

- **Randomize what you are unsure of:** link masses and centre of mass (especially the payload and battery), ground friction, motor strength, PD gains, joint damping and friction, initial pose, and push disturbances.
- **Model the actuator, not an ideal motor.** Include torque limits, a velocity-dependent torque limit, gear backlash and friction where they matter, and the real motor controller's PD loop and rate. If you have logs of commanded against measured joint motion, fit the simulator's actuator to them, or train an actuator model on them.
- **Model the delay.** Add a delay of one or more control steps between action and effect, and between the world and the observation, matching the latency you measure on the robot (USB/serial, CAN or Wi-Fi hops all add some).
- **Add observation noise** at the level of the real sensors, and filter or rate-limit actions if the real motors cannot follow step changes.

## 5. Check before hardware

1. **Sim-to-sim.** Run the trained policy in a second simulator (an Isaac Lab policy in MuJoCo, or the reverse) using the exact observation and action code you will use on the robot. If it fails there, it will fail on hardware, and this is much cheaper to find out.
2. **Same interface, both sides.** Pack observations and unpack actions with one shared function, and test it against logged sim data. Check joint order, signs, units (radians against degrees, normalized ranges), default pose offsets and action scale.
3. **Run in the real control loop at the real rate** with the motors disabled or powered down, and log what the policy would command. Look for saturation, oscillation and NaNs.
4. **On a stand, then on the ground.** Hang or prop the robot so it cannot fall or run away. Start with reduced gains or torque limits, and keep an emergency stop within reach.
5. **Watch temperature and current** from the first run. Stream joint temperature back and stop when it climbs. A gait that saturates torque in sim will overheat the motors.

## 6. Driving real hardware from the simulator

A simulator can command a real arm directly: send joint targets every control period (20 ms has worked for a hobby arm) to a small server on the robot's computer, which drives the motor bus. Have it reply with each joint's position and temperature. Add a checksum to every message. Prefer a wired link where latency matters, because Wi-Fi jitter shows up as uneven motion. For anything beyond a demo, put ros2_control (see the `ros2-control` skill) between the commands and the motors, to get limits, mock hardware and controller switching.

## 7. Close the loop: compare sim and real on the same input

The fastest way to find a gap is to replay one input on both sides and compare the outputs.

1. Record a short command sequence on hardware: steps, sinusoids, a few seconds of policy output.
2. Log, at the control rate: commanded targets, measured joint positions and velocities, motor current or torque, temperature, and timestamps.
3. Replay exactly the same commands in the simulator from the same start pose.
4. Plot each joint, sim against real. Differences in rise time and overshoot point to gains, inertia or delay; a steady offset points to gravity load, mass or calibration; a gap that grows with speed points to friction or velocity limits.
5. Change the model (not the policy) until the curves agree, record what changed, and retrain or fine-tune with the corrected model.

Keep these logs with the project. They are the evidence for every model parameter you later change.

## 8. Usual sim-to-real gaps and how to diagnose them

| Symptom on hardware | Likely cause | Check |
|---|---|---|
| Jitter or oscillation that sim never showed | Latency, PD gains or control rate differ from sim | Log real loop timing; compare a step response in sim and on the motor |
| Robot sags, falls or cannot stand | Real motors weaker, or the robot heavier, than modelled | Weigh the robot; compare torque limits; repeat the tracking test on hardware |
| Feet slip or stumble | Friction or contact model wrong | Randomize friction wider; check foot collision shapes |
| Mirror-image or wild motion at once | Joint order, sign or zero offset mismatch | Command one joint at a time from the deploy code and watch which one moves |
| Works for seconds, then drifts | State estimate (base velocity, orientation) differs from the sim's ground truth | Train on estimated, noisy observations, not privileged ones |
| Motors overheat | Policy uses high-frequency or saturated torque | Add penalties on torque and action rate; check temperature logs |
| Odd gait that scored well in sim | Reward hacking | Watch rollouts per reward term; reweight |

---
# Provenance, kept out of what the model reads: distilled from the transcripts of 7 YouTube videos by the LeRobot community, the ALOHA project (Stanford) and a seminar on UMI (Stanford/Columbia) (December 2026); paraphrased, sources in the research notes.
name: teleop-data-collection
description: How to collect demonstration data for imitation learning on a robot arm. Covers leader/follower and handheld (UMI-style) teleoperation, camera choice and placement, episode design, how many demonstrations to collect, consistency versus variation, resets, recovery episodes, dataset checks and LeRobot dataset tooling (record, resume, replay, visualise, delete, merge, push to the Hub). Use when setting up teleoperation, planning or recording a dataset, placing cameras, deciding how many episodes to record, checking a dataset before training, or working out whether a failed policy needs more or better data. Applies to real arms (SO-100/SO-101, ALOHA, Koch) and to arms in MuJoCo.
research:
  - research/teleop-and-imitation.md
---

# Teleoperation and data collection

An imitation policy can only be as good as its demonstrations. It treats every demonstration as the correct thing to do in that situation, and policies built for small datasets, such as ACT, are hit hard by each bad one. Plan the data before you record it.

## 1. Pick the teleoperation interface

| Interface | Use when | Watch out for |
|---|---|---|
| Leader/follower arms (SO-101, Koch, ALOHA, GELLO) | Default for low-cost arms. It is intuitive (simple tasks within 5-10 minutes of practice), and the leader's joint limits match the follower's, so you can't command an unreachable pose | Doubles the hardware cost; bulky; the data is tied to that arm's shape |
| Handheld gripper (UMI-style) | Data in the wild, many sites, or several robot arms | Needs pose estimation (visual-inertial SLAM), gripper-width sensing, time alignment, and filtering of poses the arm can't reach |
| Gamepad, keyboard, phone, gestures | Only one arm, or a quick setup | You must add joint, workspace and gripper limits in software; harder to give smooth, natural demos |
| SpaceMouse or VR end-effector control | Rarely | Unintuitive and high latency, which costs precision |
| Exoskeleton | The operator must move around | Tied to one robot shape |

Leader/follower notes:
- The leader only needs its encoders. Some guides say to remove the leader's servo gears so it moves freely. Without them, though, it sags and feels unstable, and keeping them lets it hold a pose. Try it before stripping.
- The follower lags if you move fast. Teleoperate slowly and smoothly.
- With a gamepad, add preset poses (start, rest) on buttons, and give feedback (vibration, light) when a limit is hit.

Handheld (UMI-style) notes:
- Use the same gripper and camera on the handheld device and on the robot, so images and actions carry over between arms.
- A wide fisheye camera covers more of the scene. Side mirrors in its view add extra viewpoints and give depth without a depth camera.
- Get the pose from visual-inertial SLAM (camera plus IMU) rather than vision alone; it survives motion blur and blank walls. Read gripper width from a fiducial marker. Soft, patterned fingers record grip force implicitly.
- Filter out demonstrated poses the target arm can't reach, given its base position and kinematics.
- Each sensor has its own latency and rate. Align them in time, and sample everything at the slowest sensor's rate (the camera's).
- Record actions as end-effector pose relative to the start of each action chunk. Absolute pose changes meaning when the scene moves, and deltas accumulate error.

## 2. Set up the arm before you record

1. Find each arm's serial port (with LeRobot's find-port script, unplug and replug), and give your user access to it.
2. Set motor IDs only if you assembled the arm yourself.
3. Calibrate each arm: put it in the middle of its range, then move every joint through its full range. Give each arm an ID, and use the same ID when recording and when running the policy.
4. Map camera indices with the OpenCV camera finder, and check which resolutions each camera really supports.
5. Fix jitter before recording. Jitter comes from the follower's position gain (P, then D) or from a computer that can't keep up with the camera streams. Turn off the live camera display first and see whether the jitter stops. Then tune P: too low and the follower lags, too high and it shakes on fine moves.
6. Stay within the payload. Low-cost hobby arms cope with light objects only; on an SO-100, keep to about 100 g over the full reach.
7. Fix the arms to the table (non-slip mats or clamps) so fast moves don't shift the base. If the base shifts, every recorded joint angle now means a different place.

In MuJoCo: drive the simulated arm from a real leader arm, a gamepad or a scripted planner. Give the simulated robot the same joint order, limits and gripper range as the real one, so the dataset can be used for either.

## 3. Cameras

- **The feed test:** with the cameras placed, do the task several times watching only the screen. If you can't, the policy can't either. Move cameras until you can.
- **Keep out of every view:** the leader arm, the operator's body and hands, the keyboard, cables you will move. If the leader is visible, the policy learns to follow the leader's image, and the leader won't be there at deployment.
- **Freeze the cameras** once recording starts. If a camera moves even slightly between recording and deployment, the policy misses the object. Rigid mounts. Mark the positions. In MuJoCo, define cameras in the model and never move them between recording and evaluation.
- If the camera must move at deployment, vary its pose on purpose across episodes, and budget for many more episodes.
- **Layout:**
  - a wrist camera that sees the gripper and the object up close;
  - one or more fixed cameras for context;
  - a top-down camera gives a cleaner background than a front camera that sees the room;
  - ALOHA used two fixed cameras and one on each wrist.
- **Use colour cameras** if the task or a language prompt mentions colour. A monochrome wrist camera makes "the green part" impossible to find.
- **Count and resolution** cost compute in recording, training and inference. A small PC may handle two streams but not three. Start at a modest resolution; go higher only if the policy needs detail. Check what the policy accepts before choosing (some VLAs downscale anyway).
- **Scene:** keep everything except the arm and the task objects static. Hold the lighting constant. Avoid strong shadows and reflective surfaces; a matte, high-contrast mat helps. A transparent or slim gripper blocks less of the view.

## 4. Design the episode

Write the episode down before recording. Specify:
- **Start pose:** the same every time, and the arm returns to it at the end.
- **Reset:** what goes where between episodes, and how much it varies (see section 5).
- **The task string**, accurate and the same every time. It is nearly irrelevant for single-task ACT but essential for language-conditioned VLAs.
- **The success condition.**
- **Recurring actions done the same way every time**, for example open the gripper at the very start, and open it fully on release so the object clearly leaves the fingers.

Then check the task against what the policy will see:
- **The snapshot test.** A chunking policy sees only the current joint state and one image per camera, then runs a chunk blind. At every moment, the next step must be clear from that snapshot alone. A path that crosses itself (a figure-eight) fails: at the crossing, nothing shows which way to go. Make phases visible (object in gripper or not, object on conveyor or not), or choose a policy with history.
- **No pauses.** A long pause at the start teaches the robot not to move. A pause before release teaches it to freeze there. Keep the motion continuous.
- **Teach idle behaviour.** If the robot should wait when there is nothing to do, record episodes of waiting. Otherwise it will twitch toward its usual first move.

## 5. Consistency and variation

Be consistent in how you do the task. Vary only what will vary at deployment, and cover it.

- Single-task policies trained from scratch (ACT) barely generalise beyond what they saw. If every demo picks from the front, the robot won't pick from the side.
- Cover the space the object can occupy: spread start positions over a grid across the whole workspace, including the extreme left, right, near and far. The edges are where policies fail first.
- Add object orientations if they will vary.
- Do one style per task when you can (always pass an obstacle on the same side). Policies that average modes will drive through the middle.
- Tape marks help put the object back in the same spot, but they appear in the image. Prefer marks outside the view, or keep the marks there at deployment too.
- Record where you will deploy: same table, lighting, background and objects.

## 6. How many demonstrations

Sources give these figures. Treat them as starting points, not guarantees.

| Situation | Figure reported |
|---|---|
| ACT, simple single-arm pick-and-place, fixed scene | About 50 episodes; 60 worked well and tolerated a moved cup |
| ACT, very small dataset (about 16) | Succeeds only at the trained positions |
| ACT on fine bimanual tasks (ALOHA) | 50 demos per task (about 10 minutes of data), 80-90% success, objects varied along a 15 cm line |
| Fine-tuning SmolVLA on a bimanual handover | 30 episodes failed; estimated 50-100 needed |
| Generalising over a workspace with ACT | About 10 episodes per region of the workspace, staggered across it |
| Colour/lighting augmentation in training | Only worthwhile with 100+ episodes |

Time it: a simple pick-and-place took about 45 minutes for 65 episodes, not counting setup. A hard bimanual handover took about 1.5 hours for 30 episodes, some of them unusable. Budget for practice and for discarded takes.

## 7. Recovery episodes

Record only good behaviour, but don't leave the robot helpless. If evaluation shows it often lands in a bad state (a tipped bowl, an object pushed aside), record a few episodes that *start* from that state and recover. It learns the fix without learning the mistake. A state never seen in training (an object knocked over, an object behind the fingers) gets no sensible response.

## 8. Recording with LeRobot

- `lerobot-record` (or `python -m lerobot.record`, depending on version) takes the follower, the leader, the cameras, the dataset repo id, the episode count, the task string, the episode length and the reset time.
- Keys while recording:
  - right arrow ends the episode early;
  - left arrow discards and re-records it;
  - Escape stops and saves everything recorded so far.
  If the arrow keys don't work on Linux under Wayland, launch from an X terminal such as xterm.
- Re-record any episode you didn't like; don't plan to clean it up later.
- To add episodes, use `resume`: the count now means episodes to add, and you must not delete the existing dataset folder. To start over, delete the local folder first.
- The dataset is pushed to the Hugging Face Hub by default, so cloud training can pull it directly. Make it private if needed.
- The format stores the leader's positions as **action** and the follower's as **state** (observation), plus one video per camera.
- Use the same LeRobot version for recording, training and deployment. Dataset formats and dependencies change between versions.

## 9. Check the dataset before training

- [ ] Replay every episode on the follower (LeRobot's replay script). It replays motor commands only. Delete episodes with jitter, a long idle start, a pause before release, a dropped object or a collision.
- [ ] Watch every camera video (the Hub's dataset viewer or LeRobot's visualiser). No people, leader arm or keyboard in view. No camera moved. Exposure is steady.
- [ ] Plot action and state for a few episodes. Look for jumps, flat dead spans and gripper values that never fully open or close.
- [ ] Episode count and total frames (fps × seconds × episodes). You need total frames to plan training steps.
- [ ] The workspace is covered: list the object start positions and look for gaps, especially at the edges.
- [ ] Every episode uses the same task string, and its success condition is met.
- [ ] Delete bad episodes and merge datasets with LeRobot's dataset tools. Keep a note of what was removed and why.

## 10. When a trained policy fails, check the data first

| Symptom | Likely data cause | Fix |
|---|---|---|
| Misses the object it should grasp | A camera moved since recording | Restore the camera pose, or record with varied camera poses |
| Freezes mid-task | Pauses in the demos | Re-record without pauses; consider a longer action horizon |
| Fails near workspace edges | No episodes there | Add episodes at the extremes |
| Doesn't move at all from the start | Long idle starts in the demos, or a scene far from training | Trim or re-record; check the scene matches |
| Twitches toward the task when idle | No idle demonstrations | Record waiting episodes |
| Ignores colour or language cues | Monochrome camera or a wrong task string | Colour cameras; fix the string |
| Follows the operator rather than the task | Leader arm or operator visible | Re-place cameras, re-record |
| Fails on the exact training setup too | Calibration, camera index or config mismatch, not data | Fix the setup before recording more |

In simulation the same rules apply. Scripted demos are perfectly consistent, so add the variation you want on purpose (object poses, lighting, textures). Check that the camera names, image sizes, joint order and control rate in sim match the real robot if the data or policy is meant to move between them.

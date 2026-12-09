# Teleoperation and imitation learning on low-cost arms

What was gathered: the transcripts of seven YouTube videos on collecting demonstrations and training imitation policies: five from the LeRobot community (LR-ACT, LR-TIPS, LR-VS, LR-HOME, LR-DATA), the ALOHA project video (ALOHA) and a seminar presentation of the Universal Manipulation Interface (UMI). They were gathered in December 2026 with youtube-transcript-api 1.2.2 (auto-captions). The raw transcripts are not kept in this library (copyright); everything below is paraphrased, and each point is cited as [CODE m:ss]. Points the captions leave unclear are marked "(uncertain)".

Source quality, in short: LR-ACT is a long live demo with dead air while the maker debugs a CUDA run (about 75:00 to 83:00) and some caption stutter, but it is the richest source on hyperparameters and evaluation. LR-TIPS, LR-HOME and LR-VS are clean. LR-DATA is short but frank about failure. The ALOHA upload is a third-party re-upload of the project video with unrelated crypto spam tacked on at the end (ignore it); its numbers match the project's claims but the caption for chunk size may be wrong. UMI is a lab seminar summary, not the authors; the captions spell UMI as "G Am I"/"GMI", ALOHA and GELLO as "lower and yellow", and Diffusion Policy as "fusion policy".

## 1. Choosing a teleoperation interface

- **Leader/follower arms** are the default for low-cost arms: read the leader's joint encoders and send those positions to the follower as commands [LR-HOME 4:30]. Anyone can learn simple tasks with it in 5 to 10 minutes [LR-HOME 5:58]. Its big advantage: the leader's physical limits match the follower's, so you can never command an unreachable pose [LR-HOME 9:12].
- Drawback: it doubles the hardware cost, and the leader's motors are used only as encoders [LR-HOME 6:32].
- The official SO-100 guide suggests removing the gears from the leader's servos to make it move freely. One maker kept the gears and prefers it: the leader holds its pose instead of sagging, and others who removed them found the arm soft and unstable [LR-HOME 7:13].
- **Gamepads, keyboards, phones and gestures** work too, but you must add the joint and workspace limits in software. One maker made the controller vibrate when the arm hit the floor or the gripper limit, and added buttons for preset poses such as the start position [LR-HOME 8:59, 9:51]. None of these were in the official library at the time [LR-HOME 11:30].
- A **3D SpaceMouse or VR** device that sets the end-effector pose is unintuitive and has large control latency, which costs precision [UMI 1:45].
- **ALOHA vs GELLO:** ALOHA's leader has the same form factor as the follower. GELLO makes the leader smaller, so the setup takes less room. Both are intuitive, open source and 3D printable, but both are bulky, can't easily go out into the world, and their data is tied to one robot shape [UMI 2:48].
- **Exoskeletons** let the operator walk around, but they are also tied to one embodiment [UMI 3:54].
- **Handheld grippers (UMI):** the collector holds a gripper that matches the robot's end effector and does the task by hand (for example, washing a dish). The same gripper is then mounted on the robot. It is portable, it is not tied to one arm because the end effector stays the same, and it collects data faster than a SpaceMouse [UMI 4:26, 5:12, 10:50].
- ALOHA's bimanual teleoperation rig cost about $20k and could teleoperate precise (zip-tie threading), dynamic (ping-pong juggling) and contact-rich tasks [ALOHA 1:14]. An SO-101 costs about 240 EUR to build yourself or about 260 EUR pre-assembled, and the maker could not tell the two apart in use [LR-VS 2:52]. An SO-100 costs about $130 in parts, takes about 20 hours of printing per arm and about an hour to assemble [LR-HOME 1:03, 1:49].

## 2. Setting up the arm before recording

- Install LeRobot in a conda (miniforge) environment, add ffmpeg, then `pip install -e .`; uv speeds this up [LR-ACT 3:25, 5:27]. Python version garbled in captions (uncertain).
- Find each arm's serial port by unplugging and replugging it while the find-port script runs, then grant port permissions [LR-ACT 7:03]. Motor ID setup is only needed if you assembled the arm yourself [LR-ACT 8:50].
- Calibrate each arm: put it in the middle of its range, then move every joint through its full range so the min/max are recorded. Give each arm an ID and reuse that ID when recording and evaluating [LR-ACT 9:35, 10:10]. Running teleop the first time forces calibration [LR-ACT 10:10].
- Use the OpenCV camera finder to map camera indices; it saves a still from each camera so you can tell which is which [LR-ACT 13:20]. Check which resolutions each camera actually supports before setting them [LR-ACT 15:04].
- **Jitter in the follower** has two causes: the position controller's P (and D) gain, and a computer that can't keep up with the image stream [LR-ACT 18:20]. Turning off the live camera display (Rerun) alone made teleop noticeably smoother [LR-ACT 19:47]. Lowering P makes the follower lag and become hard to control; raising it (the maker tried 32) makes it jitter on fine moves. The maker went back to a moderate value (captioned as 8; uncertain) [LR-ACT 20:50-23:03]. Others fixed random jitter by tuning the P coefficient in the follower's code [LR-HOME 16:22].
- The follower lags the leader if you move fast: teleoperate slowly and smoothly [LR-VS 1:58].
- **Payload:** the SO-100 cannot lift more than about 400-500 g. 200-300 g works close to the base, and 100 g or less works over the whole range. Stronger 12 V servos help; the default servos are weaker (about 200 g) [LR-HOME 12:44-15:16]. Reach is a little over 40 cm [LR-HOME 11:54].
- Put silicone mats under the arms so fast moves don't slide them on a slippery table [LR-HOME 24:59].

## 3. Cameras and their placement

- **Rule of thumb:** place cameras so that you could do the task while looking only at the camera feeds [LR-DATA 1:30; LR-HOME 26:35]. Test this before recording: do the task a few times watching only the feeds, and if you can't, rearrange [LR-HOME 26:51-27:49].
- **Disagreement:** one maker says that while recording you should look only at the screen, because that is all the robot gets, and calls looking at the scene a kind of cheating [LR-ACT 31:16]. Another agrees the views must make the task possible, but says that once the cameras are placed you should use every cue you have to record the best demos you can [LR-TIPS 9:13].
- **Keep the teleoperator, the leader arm, your body and your keyboard out of every view.** If the leader arm is visible, the policy learns to copy the leader's image instead of the task, and the leader is not there at deployment [LR-HOME 25:27; LR-TIPS 9:01; LR-ACT 17:17].
- **Freeze the cameras.** If a camera moves between recording and inference, the robot misses the object [LR-TIPS 7:37]. Even a slight movement of the context camera was named as one cause of a failed deployment [LR-DATA 2:37]. Moving the cameras on purpose between episodes can make the policy robust to it, but expect to record many more episodes [LR-TIPS 7:56].
- **Typical layouts:** a wrist camera plus one fixed camera [LR-ACT 6:36]. A wide-angle wrist camera that looks at the gripper, a low forward-looking camera and a top camera [LR-HOME 18:23, 21:44]. ALOHA used four RGB cameras at 480x640: two fixed and one on each wrist [ALOHA 3:07]. A top-down camera gives a cleaner background than a front camera that sees the room [LR-ACT 17:36].
- A **colour wrist camera** matters for language-conditioned policies. A monochrome wrist feed meant a VLA could not find "the green ear plug" [LR-DATA 2:45].
- **Compute limits camera count:** a small PC could not keep up with three streams but ran fine with two [LR-TIPS 8:42]. One maker said SmolVLA requires three cameras (left, right, top) while ACT does not [LR-VS 3:43] (that is the maker's setup, not checked).
- **Resolution:** higher may help but slows training and inference. ACT accepts roughly 1000 px wide; the maker believes SmolVLA cuts images down to about 500 (uncertain). Start small [LR-ACT 14:44, 16:19].
- **Background and light:** keep everything except the arm static in the image. Improvise a backdrop and hold the lighting constant [LR-DATA 1:19]. A reflective table confused the video, so one maker printed a high-contrast checkerboard mat [LR-HOME 24:22]. Avoid shadows in the image [LR-ACT 31:34].
- A transparent, symmetric gripper blocks less of the camera views [LR-HOME 18:04].
- UMI uses a GoPro with a fisheye lens for a wide view, plus two side mirrors that act as extra views and give depth implicitly without a depth camera [UMI 5:34-6:30].

## 4. Episode design and recording

- **One episode** in LeRobot's record script: reset the scene during the reset window, do the task, return to the start pose, then mark the episode done [LR-HOME 22:35-23:16].
- Recording controls: the right arrow ends an episode early (the default limit is 30 s), the left arrow discards and re-records it, and Escape stops and saves what you have [LR-ACT 30:00]. On Ubuntu under Wayland the arrow keys did not work (the keyboard input library); launching the record script from an xterm fixed it [LR-TIPS 6:46].
- Set the dataset repo id, the episode count, the task string and the reset time. With `resume` the episode count means episodes to add, and you must not delete the existing folder [LR-ACT 28:57, 33:56]. The task string hardly matters for a single-task ACT run, but it does matter for pretrained or language-conditioned models. Keep it accurate anyway [LR-ACT 29:14].
- **Be consistent:** start each episode from the same pose, and do recurring actions the same way, for example open the gripper at the very start and open it wide on release so it clearly lets go [LR-ACT 32:18, 35:26]. Put the object back in the same place for the "same position" episodes. Tape marks on the table help, but the tape shows in the image and may confuse training [LR-ACT 34:45].
- **Avoid pauses:** a long pause at the start of an episode may teach the robot not to move [LR-ACT 37:37]. Slowing down or pausing just before release taught a policy to freeze there, because the pause was longer than its prediction horizon. Fixes: don't pause, use a longer horizon, or use a model that copes with pauses [LR-HOME 36:26].
- **Demonstrations are treated as ground truth:** ACT learns from few demos, so one bad demo has an outsized effect. Don't drop the block, and curate the dataset [LR-TIPS 6:06]. Quote: "teleoperated demonstrations are taken as gospel" [LR-TIPS 6:24].
- **Recovery data:** if the robot often ends up in a bad state it can't get out of (a tipped bowl, say), record a few episodes that *start* in that state and recover. It then learns the fix without learning the mistake [LR-TIPS 8:18].
- **Pace:** about 65 episodes of a simple pick-and-place in about 45 minutes, not counting setup [LR-DATA 0:50]. A simple ball-in-cup episode takes about 10 s [LR-HOME 23:49]. A bimanual mid-air handover took about 1.5 hours to get about 30 episodes, some of them bad [LR-VS 10:40].
- Recording pushes the dataset to the Hugging Face Hub by default. That makes cloud training easy because the trainer pulls it straight from the hub [LR-TIPS 9:54].

## 5. How many demonstrations, and how much variation

- **ACT, simple single-arm pick-and-place: about 50 episodes** [LR-HOME 23:37; LR-ACT 27:23]. A policy trained on 60 episodes worked well and coped when the cup was moved [LR-HOME 34:49, 35:27]. Sixteen episodes was enough to succeed only at the trained positions [LR-ACT 40:09, 87:41].
- **ALOHA:** 50 demonstrations per task, about 10 minutes of data, gave 80-90% success on fine tasks [ALOHA 1:03, 2:24]. The four reported tasks reached 96, 84, 64 and 92% [ALOHA 2:45].
- **SmolVLA with 30 bimanual episodes failed** and made rapid, jumpy motions; ACT on the same data did better near the trained positions. The maker estimated 50 to 100 episodes would be needed for SmolVLA [LR-VS 14:26-16:57].
- **Variation must be in the data.** ACT does not generalise much: if you only teach a pick from the front, it won't pick from the side [LR-TIPS 7:12]. Cover each region of the workspace. The maker suggests about 10 episodes per region, staggered across the area, plus a few object orientations [LR-ACT 95:20]. Include episodes with objects at the far left and right edges, and use the whole workspace and range of motion [LR-HOME 36:56-37:21].
- ALOHA randomised the object position along a 15 cm line in both training and testing [ALOHA 2:38].
- Collect data in an environment as close as possible to where the robot will run [LR-HOME 21:09].

## 6. Checking a dataset

- **Replay every episode** on the follower with LeRobot's replay script. It plays back only the recorded motor commands (no cameras, no model). Delete episodes with jitter or long pauses [LR-ACT 35:53-37:56]. Replay cannot show the cameras; watch the episode videos on the Hugging Face Hub instead [LR-ACT 36:30].
- Visualise episodes: the video from each camera next to the recorded joint values. In LeRobot the leader's positions are stored as **actions** and the follower's as **state** [LR-HOME 28:06].
- Remove bad episodes before training. LeRobot has tools to delete episodes and to merge datasets [LR-VS 10:46; LR-TIPS 6:37].
- Count frames: 30 fps × 30 s = 900 frames per episode. Each frame is a training sample [LR-ACT 57:09].
- LR-DATA recorded in LeRobot dataset format v2.1 using a third-party GUI (phosphobot, captioned "Force Forbot") for recording, training and deployment [LR-DATA 0:44, 1:51].

## 7. Choosing a policy

- **ACT** is the usual first policy: small (about 80M parameters), easy, trained from scratch [LR-TIPS 0:32, 2:30; LR-HOME 30:30; LR-ACT 25:22]. It works by more or less overfitting the demonstrations: excellent near what it saw, poor away from it [LR-ACT 25:50, 87:16; LR-VS 6:13]. Quote: "ACT works essentially through overfitting" [LR-ACT 25:50].
- ACT handles poorly several ways of doing the same thing (modes) and several tasks in one model, because it outputs continuous positions and averages across modes. Around an obstacle, the average of "go left" and "go right" goes through it [LR-ACT 26:06, 45:01]. Tokenised or diffusion-style action heads capture several modes better [LR-ACT 26:35].
- **Why chunks:** a single-step behaviour-cloning policy drifts out of distribution as its errors compound. Predicting a chunk of actions shortens the effective horizon [ALOHA 0:41, 0:52]. ACT is the decoder of a conditional VAE. At test time the encoder is dropped and the style variable is set to zero (the prior mean) [ALOHA 1:48-2:19].
- **The snapshot test:** ACT sees only the current joint angles and one image per camera, then runs a chunk blind. Ask: if you opened your eyes now, could you tell what to do next? Knocking a cup off a table or sorting groceries passes. Drawing a figure-eight fails, because at the crossing point the snapshot doesn't tell which way you were going [LR-TIPS 3:11-5:57].
- **Pretrained VLAs** (SmolVLA, GR00T N1/N1.5, pi0/pi0.5) are trained on many robots and tasks and then fine-tuned on your data. They should generalise better, but they need more data than ACT for a small new task, and they are much larger: pi0/pi0.5 have over 3B parameters, about 40x ACT, which is impractical on a small PC [LR-VS 7:05-9:20; LR-TIPS 2:41].
- SmolVLA was believed to be trained mostly on single-arm data, which handicaps it on bimanual handovers [LR-VS 8:44] (the maker asked to be corrected).
- LeRobot also ships Diffusion Policy and VQ-BeT [LR-HOME 30:09]. A community decoder-only transformer (DOT, ResNet18 backbone) reportedly beat the published results on the PushT and ALOHA sim benchmarks with fewer parameters [LR-HOME 30:43-32:47] (the maker's own claim).
- **UMI trains a Diffusion Policy** on handheld data. Observations and actions are aligned in time with each sensor's latency taken into account, and everything is sampled at 10 Hz to match the slowest sensor, the camera. At deployment, commands are sent early to cover the arm's and gripper's execution latency [UMI 7:52-8:42].
- **Action representation (UMI):** absolute end-effector pose changes meaning when the scene or location changes, and delta pose accumulates error. UMI uses pose relative to the start of the chunk [UMI 8:42-9:31].
- UMI estimates the gripper pose with visual-inertial SLAM (the GoPro's IMU), which copes with motion blur and blank walls. It reads gripper width from a fiducial marker, and soft patterned fingers record grip force implicitly. Poses the target arm can't reach, given its base position and kinematics, are filtered out [UMI 6:30-7:48].

## 8. Training ACT: hyperparameters and compute

- **Chunk size:** 50 by default; at 30 fps that is about 1.7 s [LR-ACT 42:11; LR-TIPS 3:30]. Longer chunks pull in more of the future but make each forward pass slower; you might go to 100 [LR-ACT 43:56, 97:36]. ALOHA used a fixed chunk of 90 (caption; uncertain) on episodes of 600-1000 steps [ALOHA 2:28].
- **Action steps executed per chunk** (n_action_steps) matters only at inference. The maker trained with chunk 50 and executed only the first 10-15 actions (about 0.5 s) before predicting again, citing the paper, because the far end of a chunk drifts from where the robot really is [LR-ACT 43:15-44:30, 99:12-100:04]. By default LeRobot runs the whole chunk of 50 blind, then pauses to infer [LR-TIPS 3:28-3:56].
- **Observation steps:** 1. The maker believed LeRobot didn't support changing it [LR-ACT 42:57].
- **Temporal ensembling** (predict every step and blend the overlapping chunks with exponential weights; coefficient 0.01 tried) made the robot drop the cube in one test, so it was less robust there than executing part of each chunk. Test it empirically [LR-ACT 100:06-103:25].
- **KL weight** (style encoder): the paper uses 10. Very high suppresses the style latent; too low lets the model hide information in it. With a small, one-style dataset the KL loss goes to zero and the setting doesn't matter. If the data really has several styles and the active latent dimensions collapse to zero, lower the KL weight. KL annealing (bringing the style encoder in partway through training) was the maker's own fork feature [LR-ACT 44:39-48:41, 59:59-61:08].
- **Dropout and optimizer:** leave the defaults [LR-ACT 49:00].
- **Batch size:** about 4 for a few episodes, 16-32 for about 200 episodes; lower it if you run out of VRAM [LR-ACT 49:48].
- **Steps:** default 100k [LR-TIPS 10:36; LR-ACT 58:22]. Rule: total frames × 5-10 epochs ÷ batch size. Examples: 50 episodes × 20 s × 30 fps = 30k frames; at 10 epochs and batch 4 that is about 75k steps (the maker's arithmetic on screen was garbled: he said 3,000 frames and 7,500 steps) [LR-ACT 86:11]. He also said 50 episodes needs at least about 25k steps [LR-ACT 58:14]. LR-DATA suspected the default steps were too few and noted others raised them by an order of magnitude [LR-DATA 3:52].
- **Validation split:** the maker's fork holds out 10% of episodes (at most 32) and logs validation loss, and you stop when it plateaus. With 16 episodes, training loss reached about 0.11 and validation about 0.35, and validation stopped improving around 4-6k of 10k steps [LR-ACT 40:34-42:06, 62:08-63:04]. Stock LeRobot has no validation split (as the maker describes it).
- Watch the L1 (reconstruction) loss, which is the part that says the predicted actions match the demos. The gradient norm should trend toward about 1 [LR-ACT 58:30-59:57].
- **Image augmentation** (colour jitter) adds robustness to lighting, but only turn it on with at least about 100 episodes. With 16 the policy overfit to the jittered images, didn't recognise real ones, and sat still [LR-ACT 52:45-53:28, 96:00-97:05].
- **Compute:** training on CPU takes 2 weeks to 2 months; use a GPU [LR-TIPS 10:27]. On a Colab A100, 100k steps take a little over 2 hours at about $0.50/h, about $2 in total [LR-TIPS 0:57, 10:32]. On an H100, 30k steps take about 30 minutes [LR-ACT 53:55]. On a Mac (MPS), 1000 steps take 5-10 minutes [LR-ACT 53:48]. On Hugging Face Jobs, ACT trained in about 30 minutes for about $0.50 and SmolVLA in about 1.5 hours for about $1.80 (captions also give 42 and 50 cents; uncertain) [LR-VS 11:00, 11:33].
- **Inference compute:** a $300 four-core mini PC runs ACT inference in under a second per chunk, which shows as a pause every 1.5 s or so [LR-TIPS 1:37-2:23]. A MacBook Air M3 ran both ACT and SmolVLA [LR-VS 3:31].
- **Gotchas:** delete the output/train directory before restarting a crashed run, because LeRobot refuses to overwrite [LR-TIPS 12:30; LR-ACT 82:48]. Keep checkpoint saving on, or there is nothing to upload [LR-ACT 66:20-71:05]. Use the same LeRobot version for local work and cloud training. 0.4.4 needed a huggingface_hub upgrade, fixed in 0.5 [LR-TIPS 11:09]. A datasets-library version mismatch broke CUDA training until fixed [LR-ACT 83:08]. Weights & Biases uploads models by default, which eats free storage; delete old runs [LR-ACT 52:27]. Colab without Pro kills the run if the tab sleeps [LR-TIPS 13:32].
- Training logs to Weights & Biases out of the box. In simulation, evaluation results and rollout videos are logged too [LR-HOME 33:36].

## 9. Evaluating on the robot

- **First test exactly a training scenario.** Replay a training episode to see where the object was, put it back there, then run the policy. It should succeed; if not, something is broken (cameras, calibration, config) [LR-ACT 38:00-38:44, 88:17-90:00].
- Then move away from the training distribution step by step. Expect ACT to wander or not move at all when the object is somewhere it never saw [LR-ACT 91:19-92:00; LR-VS 13:27-14:01].
- **Apparent recovery is pattern matching:** the policy "goes back and tries again" only because the scene looks like an earlier frame. A knocked-over object, or an object behind the fingers, never seen in training, means no recovery [LR-ACT 93:04-94:21]. ALOHA did show reacting to disturbances and some robustness to distractors [ALOHA 2:53, 3:00].
- Run several trials per condition and count full-task successes [LR-VS 12:29].
- **Diagnosing failures:**
  - missed grasps after a camera moved: camera pose changed [LR-TIPS 7:45; LR-DATA 2:37];
  - freezing mid-task: pauses in the demos [LR-HOME 36:26];
  - fails at workspace edges: no data there [LR-HOME 36:56];
  - a VLA ignores colour words: monochrome camera [LR-DATA 2:45];
  - jumpy, rapid motion from a VLA: too little data [LR-VS 15:42];
  - ACT jitter at chunk boundaries: inherent to chunking [LR-VS 12:47];
  - "peeks" at an empty conveyor: the start state was always followed by reaching, so add demos of staying still [LR-TIPS 5:32].
- **Iterate:** collect, train, test on the real robot, find the weak spots, fix the data or the training, and repeat [LR-HOME 37:37].
- **Simulation first:** LeRobot integrates gym environments (PushT; ALOHA sim with transfer and insertion tasks) and human datasets for them, which is the cheap, reproducible place to develop or change a policy [LR-HOME 28:30-29:34].

## Video list

| Code | Maker | Title | URL |
|---|---|---|---|
| LR-ACT | LeRobot community | Train an ACT Policy for the SO-101 Robot with LeRobot | https://youtu.be/-tkEMLOLEwo |
| LR-TIPS | LeRobot community | LeRobot ACT Training Tips | https://youtu.be/pfwE4jjMMws |
| LR-VS | LeRobot community | Can $300 AI Robot Arms Learn to Hand Off? (ACT vs SmolVLA) | https://youtu.be/HYV75DvH0Sg |
| LR-HOME | LeRobot community | Running AI robotics experiments at home with LeRobot and SO-ARM100 | https://youtu.be/DeBLc2D6bvg |
| LR-DATA | LeRobot community | How to collect a LeRobot Dataset - SO101 - GR00T N1 & ACT | https://youtu.be/LtE5BK6QLP8 |
| ALOHA | Tony Zhao (Stanford) | ALOHA: Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware | https://youtu.be/pN4Ig_aTSUo |
| UMI | UMI team (Stanford/Columbia) | Universal Manipulation Interface: In-The-Wild Robot Teaching | https://youtu.be/l1y20nulhNY |

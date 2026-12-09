# Simulation and control: research notes

These notes were gathered in December 2026 from the auto-generated captions of five YouTube videos: SKY-SIM (Skyentific), DUCK (Open Duck Mini community), ISAAC-Q (Isaac Lab community), AR-CTRL and AR-SYS (Articulated Robotics). Transcripts were fetched with youtube-transcript-api 1.2.2 and read in full; the raw transcripts are not kept in the project (copyright). Everything below is paraphrased, with at most one short quote per video, and each point is cited as [CODE m:ss]. Captions are machine-made, so some numbers and names may be misheard; those are marked "(captions unclear)". DUCK turned out to be unusable: its captions are only music and song lyrics, with no spoken explanation of the reinforcement learning (RL) it shows, so nothing below comes from it. The transcripts cover building a robot model, the Isaac Sim tools, an Isaac Lab locomotion setup, and ros2_control on a real mobile base. They say little about domain randomization, actuator modelling or the sim-to-real gap; see "Gaps" at the end.

## 1. Building the robot model for simulation

- **Model before metal.** After getting his arm to follow a target in simulation, the maker concludes that simulating an arm before building it is a good idea, rather than afterwards, which is what he usually does [SKY-SIM 22:42].
- **A first URDF is quick; a correct one is slow.** Writing a URDF for a 7-DoF arm with a gripper, with every joint moving correctly, took about two days. The inertia matrices, masses and centres of mass were still wrong, and he estimates at least a week more to get them right. He went ahead with the approximate file as a starting point [SKY-SIM 11:02–11:59].
- **Check every joint visually.** A web-based URDF viewer, where you move each joint, catches axis and limit mistakes before simulation [SKY-SIM 11:59–12:15]. Inside Isaac Sim, the Physics Inspector lists every joint of the articulation, so you can move each one in turn (gripper fingers, then axes 7 down to 1) [SKY-SIM 14:45–15:23].
- **Import settings that matter (Isaac Sim URDF importer).** For an arm: fix the base link, and untick the option to parse mimic joints (captions say "praise mimic joint"; the exact option name is unclear) [SKY-SIM 14:02–14:22]. For a legged robot: import it as a mobile base, not fixed [ISAAC-Q 4:01–4:11].
- **Follow the naming convention of the framework's built-in robots.** To reuse Isaac Lab's default quadruped files, name the body `trunk` and the joints `hip`, `thigh` and `calf` with a prefix for each leg. Name the links after their joints, and add fixed foot joints and foot links, because the rewards are computed from the feet [ISAAC-Q 2:23–2:58]. To adapt another quadruped, swap in its mesh files and change the link origins [ISAAC-Q 2:58–3:07].
- **Generate URDF from xacro, and keep xacro as the source.** Build the package with colcon, source the setup, then run xacro to produce the URDF (xacro has to be installed) [ISAAC-Q 3:07–3:45]. Any physical fix you find in the simulator, such as the centre of mass, goes back into the xacro, and you regenerate [ISAAC-Q 5:26–5:33].
- **Train on the simulator-native asset.** In Isaac Lab you save the tuned robot as a USD file and train on that, not on the scene file you tuned it in [ISAAC-Q 5:42–5:54; SKY-SIM 13:04–13:57].

## 2. Settling the model: initial pose, gains and stability

- **Spawn height is the start state of every episode.** Place the robot just above the ground, because that height becomes the initial state at the first step of every training episode [ISAAC-Q 4:19–4:29].
- **Default joint angles.** For the custom quadruped: thigh −50°, calf 100°, and a small angle on the hips [ISAAC-Q 4:43–5:01]. The same values go into the articulation config used for training [ISAAC-Q 6:52–7:01].
- **Drop test.** Start the simulation and check that the robot is stable: all four feet should touch the ground at almost the same moment as it falls [ISAAC-Q 5:01–5:11].
- **If it bounces or shakes, soften it.** Because the robot is dropped onto the ground, lower the joint stiffness and raise the damping. The tutorial used stiffness 60 and damping 1.5 [ISAAC-Q 5:14–5:23]. If it is still unstable, adjust the trunk's centre of gravity [ISAAC-Q 5:26–5:31]. The joint configuration "also plays an important role in robot stability" [ISAAC-Q 7:08].
- **Tune gains by tracking error (Isaac Sim Gain Tuner).** A sinusoidal gain test moves every joint and plots commanded against observed position (and velocity). Close tracking means the model is right [SKY-SIM 15:29–15:58]. When tracking is poor, the cause is usually wrong torque limits or wrong link masses; fix them in the joint and link properties [SKY-SIM 16:02–16:14]. Good convergence also depends on the real design: joints strong enough for the arm's weight, and commanded speeds the motors can reach [SKY-SIM 16:17–16:32].
- **Two approaches to gains.** SKY-SIM tunes gains until the simulated joints track their commands. ISAAC-Q lowers stiffness on purpose to make the spawn drop stable. Both check against an observed behaviour, but the transcripts give no rule for choosing gains that match a real motor.

## 3. Isaac Sim workflows and hardware

- **Hardware floor.** The minimum stated is a Core i7 or Ryzen 5, 32 GB RAM and an RTX 3070. The maker used Ubuntu 22.04, a Ryzen 7, 64 GB and an RTX 4080 (captions say "480"). Install the recommended GPU driver; ticking the third-party drivers option during Ubuntu installation installs NVIDIA's driver for you [SKY-SIM 4:48–5:45]. The download is about 9 GB [SKY-SIM 6:54]. A startup warning asked him to disable IOMMU in the BIOS, and doing so cleared it [SKY-SIM 7:08–7:20]. (The Omniverse Launcher install path shown may be out of date.)
- **Three ways to work.** (1) The GUI, for building scenes. (2) Extensions, built-in or your own in Python. (3) Standalone Python scripts, which give full control, can run headless, and are the recommended route for large-scale RL training [SKY-SIM 8:30–9:37].
- **The shape of a standalone script.** Create the world, add the robot USD to the stage, define the gripper (the link the fingers attach to, each finger, open and closed positions), set default joint positions, add a ground plane, reset, then step in a loop and read observations [SKY-SIM 17:09–18:36].
- **Motion generation (RMPflow).** Use a robot-descriptor YAML that names the joints, plus the RMPflow common YAML, with most values left at their defaults. Change the joint-limit buffers to one value per joint (7 for a 7-DoF arm) and the end-effector link (the link the gripper fingers attach to) [SKY-SIM 19:44–20:43]. The controller also needs the URDF path [SKY-SIM 20:53–21:07]. When the target is out of reach, the arm gets as close as it can [SKY-SIM 22:24–22:33].

## 4. RL training setup (Isaac Lab, RSL-RL)

- **Start from a shipped task.** Isaac Lab ships a quadruped locomotion config and several predefined quadrupeds (each with an ID registered in the package's `__init__`). You train one with the RSL-RL `train.py` script, giving a task name and a number of environments [ISAAC-Q 0:41–1:45]. For a custom robot, copy a built-in robot's folder (A1) and change only the robot config [ISAAC-Q 1:54–2:05, 6:00–6:42].
- **Training length.** At first the robot falls almost at once; after about 40,000 iterations it walks reasonably well on flat ground, and further tuning makes it smoother [ISAAC-Q 0:09–0:24]. (The iteration count is from captions; treat it as rough.)
- **Reward weights set the gait.** Of all the settings, the reward weights matter most: how you weight them changes the gait the robot learns [ISAAC-Q 7:27–7:39]. Most rewards are Isaac Lab's built-in ones; there is one locomotion-specific reward that encourages the robot to lift its feet [ISAAC-Q 7:53–8:25].
- **Termination.** An episode ends on timeout, or when the contact force on a chosen body (the trunk) passes a threshold, which means the robot has fallen [ISAAC-Q 8:33–8:51].
- **Flat and rough variants.** The flat-ground config changes several reward weights, has no terrain, and drops the height scan from the observations [ISAAC-Q 8:51–9:06, 9:51–9:57].
- **Policy network.** Actor and critic both take the robot state as input, and each has three hidden layers. The actor outputs joint angle targets and the critic outputs a value [ISAAC-Q 9:29–10:16]. The actor is stochastic (the mean and log standard deviation of a Gaussian that actions are sampled from, which drives exploration); the critic is deterministic [ISAAC-Q 10:16–10:38].
- **PPO hyperparameters.** These are usually left alone, since they are already tuned for most problems [ISAAC-Q 10:56–11:08]. RSL-RL is described as a simple implementation that runs entirely on the GPU [ISAAC-Q 9:09–9:23].
- **Monitor, then replay.** Watch the curves in TensorBoard, then run `play.py` to see the trained policy [ISAAC-Q 12:00–12:38]. Neither the transcript nor its visuals (as captioned) give target values for the curves.

### Reaching with a simple arm, and a termination that teaches the wrong thing

From a Mandarin lesson with no captions, transcribed with Whisper and translated (see the video list).
- **Discrete and continuous actions need different methods.** Discrete actions (turn left or right a step) suit Q-learning or DQN. Continuous joint values suit policy gradient, DDPG or PPO; A3C and PPO handle both. The lesson uses DDPG (an actor that chooses actions, a critic that scores them) for a 2-joint arm [MF-RL4 0:48–2:13].
- **Train headless, evaluate rendered.** Unlock the viewer from the 60 Hz screen refresh while training so the simulation runs as fast as it can, then turn vsync on for evaluation so a person can see the motion. Save the trained networks and restore them for evaluation, with one flag switching between the two modes [MF-RL4 3:14–7:11].
- **The termination taught a fling.** The episode ended as soon as the fingertip touched the goal, so after a few hundred steps the arm learned to swing the finger through the goal rather than stop on it. Training also did not converge well. The maker's diagnosis: the goal must be to reach the point and stay there a while, so the next lesson changes the episode's end condition [MF-RL4 7:49–8:53].

## 5. Bridging simulation to a real arm without ROS

- **Simulator as the commander.** The Isaac Sim script reads joint positions from its observations and sends them over UDP every 20 ms to a UDP server on a Jetson Orin Nano, which drives the servos. The Jetson talks to the motor bus through an OpenRB-150 board and a USB adapter (captions unclear). The link runs over Wi-Fi [SKY-SIM 23:29–26:12].
- **Checksum and read-back.** Each message carries a checksum. The reply returns the position and temperature of every joint, including the gripper, and temperatures are printed every 50 iterations so an overheating joint can be stopped and left to cool [SKY-SIM 24:15–25:30].
- **Watch temperature on a new arm.** He expected heat to be the main problem and added heat sinks to the drivers of axes 2 to 5 [SKY-SIM 0:30–0:55]. In use, the hottest joint read about 46 (unit not stated, presumably °C), which he judged acceptable [SKY-SIM 28:42–28:51]. He said of the heat: "it's not so bad" [SKY-SIM 28:56].
- **Next steps he named.** Self-collision and environment collision avoidance, and camera perception trained on photorealistic synthetic images [SKY-SIM 30:34–30:54].

## 6. ros2_control architecture

- **Not ros_control.** ROS 1's ros_control and ROS 2's ros2_control share ideas but are separate systems that do not work together [AR-SYS 0:42–1:08].
- **Three parts.** A controller manager in the middle, controllers on one side, hardware components on the other. The controller manager loads controllers at runtime and links them to hardware [AR-SYS 1:15–1:40; AR-CTRL 1:11–1:55]. There is also a resource manager, built in, which you only think about when resources are shared [AR-SYS 15:22–15:30].
- **Controllers are per kind of robot, not per robot.** A JetBot and a TurtleBot are both differential-drive robots, so one diff_drive_controller from ros2_controllers drives either; only the hardware component and parameters change [AR-SYS 1:43–2:26, 19:08–19:17].
- **Data flow for a diff-drive robot.** A body velocity request (Twist, of which only linear x and angular z are used) goes into diff_drive_controller. The controller turns it into abstract wheel velocities, and the hardware component turns those into motor commands [AR-CTRL 0:31–1:50].
- **joint_state_broadcaster.** It reads the positions the hardware reports and publishes them on `/joint_states`, so robot_state_publisher can compute the transforms. It is optional for a wheeled base but makes the system complete [AR-CTRL 1:57–2:16].
- **Hardware component types.** These are system, sensor and actuator. Choosing a system lets one `write` command both motors and one `read` read both, which is simpler than separate actuators [AR-SYS 6:02–6:16].

## 7. Writing a hardware component (plugin)

- **Template.** Start from the ros2_control demos (example 2, a diff-drive system), and strip out simulation and materials so you can see what matters [AR-SYS 2:45–3:23].
- **Build as a plugin library.** In CMake, use `add_library` instead of an executable, and add a `pluginlib_export_plugin_description_file` line. The plugin XML gives a name, a type, and the base class `hardware_interface::SystemInterface` [AR-SYS 5:04–6:04]. Export the class with the pluginlib macro at the end of the source [AR-SYS 9:40–9:44].
- **State held by the class.** Keep a command vector and a state vector, which the controller writes to and reads from directly. Your code writes whatever is in the command vector out to the motors, and fills the state vector from them [AR-SYS 6:54–7:19].
- **Lifecycle.** `on_init` reads parameters (motor pins) and checks that the expected joints and interfaces exist, then sets up the bus. `on_activate` enables the motors and sets their speed to zero. `on_deactivate` sets them to zero again, to stop any motion [AR-SYS 7:21–9:07].
- **read/write.** `write` sends each command to its motor. `read` can be a no-op that returns OK when there are no sensors [AR-SYS 9:10–9:40].
- **API churn.** The hardware-interface API changed after ROS 2 Foxy, so older components need rewriting [AR-CTRL 2:53–3:05]. One popular serial library was never released for ROS 2 and has to be built from source [AR-CTRL 3:24–4:21].

## 8. URDF `<ros2_control>` tag and controller config

- **The tag.** It sits in a xacro macro included in the robot description: `<ros2_control type="system">`, with `<hardware><plugin>` naming your plugin plus `<param>`s for it (pins; or serial device, baud and so on) [AR-SYS 10:05–10:56; AR-CTRL 6:30–7:46]. Then one `<joint>` per moving part, each listing its `command_interface`s and `state_interface`s (position, velocity, effort, or custom) [AR-SYS 11:13–11:44].
- **Mock hardware switch.** A `use_mock_hardware` argument loads a generic (mock) system in place of the real plugin, so the whole stack runs on a desktop without the robot [AR-SYS 10:56–11:13, 15:39–15:43].
- **Command units are whatever the hardware takes.** The JetBot motors take −1 to 1, from full reverse to full forward, not rad/s. Speeds therefore cannot be mapped to real units, and the limits in the controller YAML were found by trial [AR-SYS 11:46–11:58, 14:15–14:46].
- **Open loop when there are no encoders.** The JetBot still declares a velocity state interface, but nothing measures it, so `read` does nothing and diff_drive_controller is set to `open_loop` [AR-SYS 12:00–12:57]. Without feedback, accuracy drops; with feedback you can often run faster and more accurately [AR-SYS 12:28–12:45]. **Contrast:** AR-CTRL's robot has encoders and exposes four state interfaces (position and velocity per wheel), and runs closed loop [AR-CTRL 3:05–3:19].
- **Controller YAML.** Under `controller_manager`, declare each controller by name and type (here `diff_drive_controller/DiffDriveController`). Then, under that name: the left and right wheel joint names, `wheel_separation` and `wheel_radius` in metres, `open_loop`, and velocity and acceleration limits [AR-SYS 13:11–14:46]. (AR-SYS describes wheel separation as the "closest distance" between the wheels; the usual definition is centre to centre. Measure carefully and calibrate as in section 10.)
- **Acceleration limits shape the feel.** Lowering max acceleration makes motion gentler; raising it makes the robot jerk to a halt [AR-SYS 19:27–19:47].
- **Hardware params for a serial motor board** (diffdrive_arduino): wheel joint names, device `/dev/ttyUSB0`, baud 57600, encoder counts per revolution (captions unclear, about 3,4xx), timeout 1000 ms, loop rate 30 [AR-CTRL 7:46–8:33]. Give the motor board a stable device name, because a lidar can also appear as `ttyUSB0` [AR-CTRL 8:02–8:09].

## 9. Bringing up the real robot

- **Install on the robot too.** ros2_control, ros2_controllers and xacro all had to be installed on the Pi, not only on the development machine [AR-CTRL 5:18–5:31, 16:02–16:11].
- **Launch file.** Expand the xacro, start `ros2_control_node` from the controller_manager package with the robot description and the controllers YAML as parameters, then start spawners for the controllers [AR-SYS 15:33–16:31; AR-CTRL 9:01–11:53]. In the Foxy-era setup the controller manager could not take the description from the topic, so it was passed in through a command substitution that reads robot_state_publisher's parameter [AR-CTRL 9:37–10:58] (newer releases may differ; not checked).
- **`use_sim_time` false on the real robot,** in both the controller parameters and robot_state_publisher. Forgetting the second one caused trouble [AR-CTRL 11:56–12:22].
- **Startup race.** The controller manager can start before robot_state_publisher is ready, and then fails. The fix used was a 3 s `TimerAction` delay on the controller manager, plus starting the spawners from an `OnProcessStart` event handler on the controller manager [AR-CTRL 12:24–14:56].
- **Read the log.** Look for the hardware being loaded, initialized and then activated. A spawner process "finished cleanly" is normal: it exits after spawning [AR-SYS 17:16–17:36].
- **Topic mismatches.** diff_drive_controller does not listen on `/cmd_vel`, so remap the teleop output to the controller's topic [AR-SYS 17:46–17:57; AR-CTRL 16:58–17:13]. Newer versions expect `TwistStamped`, not `Twist`. The apt build of teleop_twist_keyboard had a broken stamped option, so it was built from source and run with the stamped parameter and a remap [AR-SYS 18:00–18:46].
- **Prop the robot up before the first launch,** so that spinning wheels cannot make it run away [AR-CTRL 15:26–15:35]. Check that the wheels turn the expected way on the stand before putting it down [AR-CTRL 17:13–17:33]. He later drove it off the edge of the bench and smashed the sensors on its top plate [AR-CTRL 23:13–23:27].
- **Check in RViz.** With fixed frame `odom`, the transforms and robot model should be healthy, which means the controllers are up and reporting [AR-CTRL 16:48–16:59].

## 10. Calibrating odometry

- **Encoder counts per revolution.** Put tape on the wheel pointing up, set the RViz fixed frame to `base_link`, drive a while, and check that the wheel in RViz is pointing up again when the tape is. If not, fix counts per revolution: his earlier measured value was wrong [AR-CTRL 20:22–21:20].
- **Wheel radius.** Mark out exactly 1 m, restart the controller to reset odometry, set the fixed frame to `odom`, drive 1 m, and compare. Adjust the radius if they differ [AR-CTRL 21:20–22:24]. His robot also drifted right, which suggests the two wheels differ [AR-CTRL 22:05–22:12].
- **Wheel separation.** Spin 360° in place and check that the robot in RViz ends up pointing forward again. If not, adjust the separation [AR-CTRL 22:26–23:01]. An early 360° test was off, from wheel slip or controller parameters [AR-CTRL 17:54–18:24].
- **Odometry is never perfect;** that is why SLAM exists. Get it as good as you can anyway [AR-CTRL 23:02–23:10].

## 11. One description for simulation and hardware

- **Switch with a `sim_mode` argument.** Add the argument (default false) and use `xacro:if` / `xacro:unless` to pick the Gazebo ros2_control block or the real-hardware block. Joint names stay the same, so everything above the hardware layer is shared [AR-CTRL 24:13–26:30].
- **Drive it from `use_sim_time`.** sim_mode was tied to use_sim_time, so that sim time is used exactly when in simulation. He notes the opposite dependency (sim_mode setting use_sim_time) would be cleaner [AR-CTRL 26:30–27:17].
- **Setting sim time for gazebo_ros2_control.** Give it two parameter files: the shared controllers YAML, and a small one that only sets `use_sim_time: true`. That feature was then new and not yet in apt, so it was built from source on the Foxy branch [AR-CTRL 27:52–29:51].
- **Next steps named:** spline (trajectory) planning through ROS, and running the same stack in Gazebo [AR-SYS 20:10–20:30].

## Disagreements and contrasts

- **Feedback:** AR-SYS runs open loop because the JetBot has no encoders. AR-CTRL runs closed loop on encoders and calibrates them. Both use the same diff_drive_controller, and the `open_loop` flag is the switch [AR-SYS 12:45–13:00; AR-CTRL 3:05–3:19].
- **Middleware:** SKY-SIM skips ROS and streams joint targets from Isaac Sim to the robot over a hand-written UDP protocol [SKY-SIM 23:49–24:09]. Articulated Robotics puts ros2_control between commands and motors, gaining runtime controller switching, limits and a mock-hardware path. The transcripts do not compare the two.
- **Gains:** see section 2. One tunes for tracking and the other softens the joints for stability.

## Gaps (what these transcripts do not cover)

None of the five usable transcripts discuss domain randomization, actuator networks or motor models, observation noise, control latency, action filtering, sim-to-sim checks (for example Isaac Lab to MuJoCo), or deploying a trained locomotion policy to hardware. ISAAC-Q stops at `play.py` in simulation, and DUCK's captions hold no speech. Wherever the sim-to-real skill covers these topics, it uses general practice and gives no numbers. Sources for these topics should be gathered before the skill is treated as authoritative.

## Videos

| Code | Maker | Title | URL |
|---|---|---|---|
| SKY-SIM | Skyentific | Simulation took Control of my Robot Arm (NVIDIA Isaac Sim) | https://youtu.be/Eb2zuQxOBlY |
| DUCK | Open Duck Mini community | 4096 Microducks learn to walk: Reinforcement Learning, explained | https://youtu.be/N3evPHMl0aI |
| ISAAC-Q | Isaac Lab community | How to Train a Custom Quadruped Robot to Walk Using Isaac Lab | https://youtu.be/z62oU4hM1xM |
| AR-CTRL | Articulated Robotics | Using ros2_control to drive our robot | https://youtu.be/4VVrTCnxvSw |
| AR-SYS | Articulated Robotics | Building a ros2_control System | https://youtu.be/2JJApj-PNVk |
| MF-RL4 | MorvanZhou (莫烦Python) | #4 机械手臂从零开始 加入强化学习算法 (robot arm from scratch: adding RL); Mandarin, no captions: Whisper medium transcript, translated by Claude | https://youtu.be/n2v_yLShjE4 |

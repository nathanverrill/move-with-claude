---
# Provenance, kept out of what the model reads: distilled from the transcripts of 2 YouTube videos by Articulated Robotics (December 2026); paraphrased, sources in the research notes. One video names ROS 2 Foxy; API details may have moved since.
name: ros2-control
description: ros2_control architecture (controller manager, controllers from ros2_controllers, hardware components as system, sensor or actuator plugins, command and state interfaces), the URDF `<ros2_control>` tag, controller YAML, writing a hardware plugin, bringing a real robot up step by step, switching between simulation (Gazebo, mock hardware) and hardware, testing safely, calibrating odometry, and common pitfalls. Use when connecting motors to ROS 2, writing or debugging a hardware interface, configuring diff_drive_controller, joint_trajectory_controller or joint_state_broadcaster, when controllers fail to load or the robot does not move, or when one robot description has to run in sim and on hardware.
research:
  - research/sim-and-control.md
---

# ros2_control

ros2_control separates *what* to do (controllers) from *how to talk to the motors* (hardware components). A controller is written once for a kind of robot, and only the hardware component and the parameters change from robot to robot: the same diff_drive_controller drives any two-wheeled base. Note that ros2_control (ROS 2) and ros_control (ROS 1) are separate systems that do not work together; do not mix their tutorials.

## Architecture

```
command topic (e.g. cmd_vel)          /joint_states, /odom, /tf
        |                                   ^
   [controller]  -- e.g. diff_drive_controller, joint_trajectory_controller
        |  writes command interfaces / reads state interfaces
 [controller manager + resource manager]   (ros2_control_node)
        |  read() / write() every cycle
 [hardware component plugin]  -- yours, or mock_components/GenericSystem, or the simulator's
        |
     motors, encoders (serial, I2C, CAN, ...)
```

- **Controller manager** loads, configures, activates and switches controllers at runtime, and runs the read, update, write loop.
- **Controllers** come from ros2_controllers: `diff_drive_controller`, `joint_trajectory_controller`, the forward-command controllers, and `joint_state_broadcaster`, which publishes hardware state to `/joint_states` for robot_state_publisher. Write your own only when none fits.
- **Hardware components** come in three kinds: `SystemInterface` (several joints, one read and one write; the simplest choice for a robot whose motors share a bus or board), `ActuatorInterface` (one joint) and `SensorInterface` (read only).
- **Interfaces** are named per joint: command interfaces (position, velocity, effort, or custom) that controllers write, and state interfaces that they read. The resource manager makes sure that only one controller claims a given command interface.

## The URDF `<ros2_control>` tag

Put it in its own xacro macro and include it in the robot description.

```xml
<ros2_control name="RealRobot" type="system">
  <hardware>
    <plugin>my_robot_hw/MyRobotSystem</plugin>
    <param name="device">/dev/ttyUSB0</param>
    <param name="baud_rate">57600</param>
  </hardware>
  <joint name="left_wheel_joint">
    <command_interface name="velocity"/>
    <state_interface name="position"/>
    <state_interface name="velocity"/>
  </joint>
  <!-- one <joint> per moving part -->
</ros2_control>
```

- Declare only the interfaces the hardware really has. If there are no encoders, say so: run the controller open loop rather than reporting fake state.
- Keep joint names identical across the real, simulated and mock blocks, so that everything above the hardware layer is shared.
- Use `xacro:if` / `xacro:unless` on a `sim_mode` (or `use_mock_hardware`) argument to choose the block: the real plugin, the simulator's plugin (gazebo_ros2_control / gz_ros2_control), or `mock_components/GenericSystem`. The mock lets you run the whole stack on a laptop.

## Controller YAML

```yaml
controller_manager:
  ros__parameters:
    update_rate: 30            # match what the hardware loop can sustain
    base_controller:
      type: diff_drive_controller/DiffDriveController
    joint_broad:
      type: joint_state_broadcaster/JointStateBroadcaster
base_controller:
  ros__parameters:
    left_wheel_names: ["left_wheel_joint"]
    right_wheel_names: ["right_wheel_joint"]
    wheel_separation: 0.0      # metres, measured then calibrated
    wheel_radius: 0.0          # metres, measured then calibrated
    open_loop: false           # true when there are no encoders
    # linear/angular velocity and acceleration limits
```

- Command units are whatever the hardware component accepts. Controllers assume SI units (rad/s for wheels). If your motors take a normalized −1 to 1, either convert in the plugin (better, if you know the motor's top speed) or find the limits by experiment and say so.
- Acceleration limits set how motion feels: lower is smooth, higher is jerky stops. Set them before anyone drives the robot.

## Writing a hardware component

1. Copy the closest example from the ros2_control demos (example 2 is a diff-drive system) and delete the simulation and visual parts until only the hardware logic is left.
2. Build it as a library, not an executable: `add_library(... SHARED ...)`, export a pluginlib description XML naming your class with base class `hardware_interface::SystemInterface`, and end the source with `PLUGINLIB_EXPORT_CLASS`.
3. Hold two vectors in the class: commands (the controller writes to them) and states (you fill them). Export them through `export_command_interfaces` / `export_state_interfaces`.
4. Lifecycle:
   - `on_init`: read the `<param>`s and check that every joint has exactly the interfaces you expect. Fail loudly if not.
   - `on_configure` / `on_activate`: open the bus, enable the motors, **command zero**.
   - `on_deactivate`: **command zero** again, so any motion stops.
5. `read()` fills the state vector from the encoders (a no-op returning OK if there are none). `write()` sends each command to its motor. Keep both fast and non-blocking, because they run every control cycle. Set serial timeouts on purpose.
6. The hardware-interface API changed between ROS 2 releases (notably after Foxy). Match the example code to your distro, and expect older community plugins to need porting. Libraries never released for your distro have to be built from source in the workspace.

## Bring-up, step by step

1. **Install on the robot,** not only on the dev machine: `ros-<distro>-ros2-control`, `ros-<distro>-ros2-controllers`, `xacro`, and any source-only dependencies. Build with colcon and source the workspace.
2. **Run the whole stack with mock hardware first.** Controllers should load and `/joint_states` should publish, before any motor is involved.
3. **Write the launch file.** Expand the xacro into `robot_description`; start robot_state_publisher; start `ros2_control_node` (package `controller_manager`) with the description and the controllers YAML; start a `spawner` for each controller.
4. **Avoid startup races.** If the controller manager starts before the description is available, it fails. Start the spawners from an `OnProcessStart` (or `OnProcessExit`) event handler on the controller manager, or add a short `TimerAction` delay.
5. **Set `use_sim_time: false` everywhere on the real robot:** the controller parameters *and* robot_state_publisher.
6. **Give devices stable names** (udev rules, or `/dev/serial/by-id/...`), because a motor board and a lidar can swap `ttyUSB0` and `ttyUSB1` between boots.
7. **Prop the robot up** so that the wheels or arm can move freely and it cannot run away or fall, then launch. In the log, look for the hardware being loaded, configured and activated, and each controller being activated. A spawner that "finished cleanly" is normal: it exits after spawning.
8. **Check the topics.** `ros2 control list_hardware_interfaces` and `ros2 control list_controllers` should show every interface claimed and every controller active. Find the controller's real input topic with `ros2 topic list`. diff_drive_controller does not listen on `/cmd_vel` by default, and recent versions expect `TwistStamped`. Remap the teleop node and set it to send stamped messages.
9. **Drive slowly on the stand.** Confirm each wheel or joint turns the right way for each command, and that RViz (fixed frame `odom`) moves the same way. Only then put it on the floor, away from table edges.
10. **Calibrate (wheeled base):**
    - *Encoder counts per revolution:* put tape on a wheel, set fixed frame `base_link`, drive, and stop when the tape is back at the top. The model's wheel should agree.
    - *Wheel radius:* mark exactly 1 m, reset odometry (restart the controller), drive it, and compare.
    - *Wheel separation:* spin 360° in place and check that the heading in RViz returns to the start.

    Fix one at a time, in that order. Odometry is never perfect, which is what SLAM is for, but it should be close.

## Testing safely

- Mock hardware first, then hardware on a stand, then hardware on the ground.
- Set velocity, acceleration and joint limits in the YAML and URDF before the first drive, not after.
- Make `on_activate` and `on_deactivate` command zero, and check that killing the launch stops the motors.
- Keep a hardware emergency stop (power cut) within reach. Software stops depend on the software working.
- Watch motor temperature and current on new hardware.

## Common pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Controller manager exits at start | No `robot_description` yet, or a malformed xacro | Delay it or chain it with event handlers; run `xacro` by hand to see the error |
| `Package 'xacro' not found` on the robot | Installed only on the dev machine | Install it on the robot |
| Plugin not found | Plugin XML not exported, wrong class name in `<plugin>`, workspace not sourced | Check `pluginlib_export_plugin_description_file` and the names; re-source |
| Controller will not activate | Interface it needs is missing or already claimed | `ros2 control list_hardware_interfaces`; match the joint and interface names exactly |
| Teleop runs but the robot does not move | Wrong topic, or Twist sent where TwistStamped is expected | Remap to the controller's topic; send stamped messages |
| Nothing moves in sim after editing for hardware | `use_sim_time` and sim_mode out of step | Drive sim_mode from one launch argument and derive the rest from it |
| Robot moves, odometry drifts | Wrong encoder counts, radius or separation; or wheel slip | Calibrate as above |
| Speeds do not match the commanded m/s | Hardware takes normalized commands; open loop | Convert units in the plugin, or add encoders and close the loop |
| apt build of a tool is missing a feature or has a bug | Release lags the source | Build that package from source on your distro's branch |

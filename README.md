# Feather robot for ROS 2

The Feather robot (hardware version 0.6.0) for simulation and motion planning, no robot needed:

- **`feather_description`**: the robot model (URDF and meshes).
- **`feather_moveit_config`**: MoveIt 2 for it, with a demo that plans and moves the robot in RViz.

Works on **ROS 2 Humble** (Ubuntu 22.04) and **ROS 2 Jazzy** (Ubuntu 24.04).

## Setup (once)

You need ROS 2 installed ([Humble](https://docs.ros.org/en/humble/Installation.html) or
[Jazzy](https://docs.ros.org/en/jazzy/Installation.html), the `desktop` variant) and its build tools:

```bash
sudo apt install ros-dev-tools
sudo rosdep init && rosdep update
```

Then build this repository in a workspace. The commands are for bash; in zsh, use `setup.zsh` wherever they say
`setup.bash`.

```bash
source /opt/ros/humble/setup.bash              # your ROS: humble or jazzy

mkdir -p ~/feather_ws/src
git clone https://github.com/featherinc/feather-ros2.git ~/feather_ws/src/feather_ros2

cd ~/feather_ws
rosdep install --from-paths src --ignore-src -y     # installs MoveIt, ros2_control, ...
colcon build
```

## Try it

In each new terminal, first:

```bash
source ~/feather_ws/install/setup.bash
```

**See the robot.** A slider window moves each joint:

```bash
ros2 launch feather_description view_robot.launch.py
```

**Plan and move it with MoveIt:**

```bash
ros2 launch feather_moveit_config demo.launch.py
```

RViz opens with the robot and a MotionPlanning panel (give it a few seconds). In the panel's **Planning** tab:

1. Choose a **Planning Group**, for example `left_arm`.
2. Drag the colored marker at the hand to a new pose, or pick a **Goal State** such as `home`.
3. Press **Plan**, then **Execute**. The simulated robot moves to the goal.

**RViz closes at once with "Unable to create the rendering window"?** That is RViz on a Wayland desktop. Run it
through X11 instead: `export QT_QPA_PLATFORM=xcb` (add it to `~/.bashrc` to keep it), then launch again.

**Controllers fail to load ("already loaded") or RViz crashes?**
Another computer on your network is running ROS on the same ROS domain, and the two demos are mixing. Pick a domain
no one else uses, in every terminal (add it to `~/.bashrc` to keep it): `export ROS_DOMAIN_ID=17` (any number
0-101).

## The robot

A mobile base with three swerve wheels, a torso that lifts, a two-axis neck, and two 7-joint arms with a parallel
gripper each.

| Planning group | Joints |
|---|---|
| `left_arm`, `right_arm` | `Sp` shoulder pitch, `Sr` shoulder roll, `Sw` shoulder yaw, `Ep` elbow, `Ww` wrist yaw, `Wp` wrist pitch, `Wr` wrist roll; `L` or `R` at the end |
| `torso` | `TvC`, the lift: 0.6 m of travel |
| `head` | `NwC` neck yaw, `NpC` neck pitch |
| `arms` | both arms together |
| `whole_body` | both arms, the torso and the head |

- Each hand is the end effector of its arm. Link names come from the CAD model and name the part, not the joint that
  moves it, so each hand mounts on the last arm link, after the wrist roll `Wr`.
- The model's root link is `base_footprint`, the robot's forward-facing body frame on the floor (as REP-120 names
  it), with `base_link` above it; a live robot publishes `odom -> base_footprint -> base_link`, so the same frames work
  in simulation and on the robot.
- The wheels and the gripper fingers are in the model but not planned for.
- The simulation runs one trajectory controller per arm, one for the torso and one for the head. A plan for `arms` or
  `whole_body` runs through several of them at once.

## More

**Launch options.** `ros2 launch feather_moveit_config demo.launch.py --show-args` lists them:

| Option | Default | |
|---|---|---|
| `use_rviz` | `true` | `false` runs MoveIt without a window |
| `use_sim_time` | `false` | `true` under a simulator that publishes `/clock` |
| `ros2_control_hardware_type` | `mock_components` | `isaac` for Isaac Sim: **untested**; needs your own Isaac Sim scene publishing `/isaac_joint_states` with the URDF's joint names, and `topic_based_ros2_control` (`ros-humble-topic-based-ros2-control` on Humble, built from source on Jazzy); see [feather_moveit_config's README](feather_moveit_config/README.md) |

**MoveIt or RViz alone**, next to your own simulator's controllers: `move_group.launch.py` and
`moveit_rviz.launch.py` in `feather_moveit_config`.

**The model in your own tools:** `feather_description/urdf/feather.urdf.xacro` is the robot alone, meshes as
`package://feather_description/...` paths.

**Editing the MoveIt config** in MoveIt Setup Assistant:

```bash
sudo apt install ros-humble-moveit-setup-assistant   # your ROS: humble or jazzy
ros2 launch feather_moveit_config setup_assistant.launch.py
```

**Collision shapes.** MoveIt checks collisions against simplified meshes (`feather_description/meshes/collision`). How
far each strays from the real part, and the safety margin MoveIt adds, are in
[feather_description's README](feather_description/README.md).

**Seeing it from another computer.** Set up and build this repository on both computers (Setup above), on the same
network. Both need the same ROS domain and middleware. Add to `~/.bashrc` on each, then open new terminals:

```bash
export ROS_DOMAIN_ID=42                     # any number 0-101, the same on both
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
```

Then run MoveIt without a window on one computer and RViz alone on the other:

```bash
ros2 launch feather_moveit_config demo.launch.py use_rviz:=false      # the first computer
ros2 launch feather_moveit_config moveit_rviz.launch.py               # the second
```

## Layout

The packages follow common ROS 2 conventions: `feather_moveit_config` is laid out as MoveIt Setup Assistant writes it
(like MoveIt's `panda_moveit_config`), `feather_description` like Universal Robots' `ur_description`.

```
feather_description/
  urdf/feather.urdf.xacro          the robot
  meshes/visual/                   the CAD meshes, for display
  meshes/collision/                simplified copies, for collision checking
  launch/view_robot.launch.py      the model in RViz with joint sliders
feather_moveit_config/
  config/                          SRDF, kinematics, limits, controllers, ros2_control, RViz layout
  launch/demo.launch.py            MoveIt + RViz on simulated controllers
  launch/move_group.launch.py      MoveIt alone
  launch/moveit_rviz.launch.py     RViz with the MotionPlanning panel
  launch/setup_assistant.launch.py MoveIt Setup Assistant
  test/test_demo_launch.py         plans and executes a goal for each arm, the torso and the head
```

## Tests

```bash
colcon test --packages-select feather_moveit_config && colcon test-result --verbose
```

starts the demo without a window and plans and executes a goal for each arm, the torso and the head. `./test.sh`
runs the build, that test, `view_robot.launch.py` and the demo with RViz in clean official Humble and Jazzy Docker
images (logs in `test/out/`).

## License

Copyright 2026 Feather Robotics Inc. Licensed under the [Apache License 2.0](LICENSE).

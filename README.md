# Feather robot for ROS 2: description and MoveIt

The Feather robot (hardware version 0.6.0) as two ROS 2 packages, for simulation and motion planning without a robot:

| Package | What it holds |
|---|---|
| [`feather_description`](feather_description/) | The URDF and its meshes |
| [`feather_moveit_config`](feather_moveit_config/) | The MoveIt 2 configuration and a demo that runs MoveIt and RViz on simulated controllers |

Made for **ROS 2 Humble** (Ubuntu 22.04); also tested on **ROS 2 Jazzy** (Ubuntu 24.04).

## Quick start

You need ROS 2 Humble or Jazzy (`ros-humble-desktop`, or `ros-base` plus `ros-humble-rviz2`), the build tools
(`ros-dev-tools`) and rosdep initialised once (`sudo rosdep init && rosdep update`).

```bash
source /opt/ros/humble/setup.bash          # or jazzy, in every new terminal (or add it to ~/.bashrc)

# 1. A colcon workspace with this repository in it
mkdir -p ~/feather_ws/src && cd ~/feather_ws/src
git clone <this repository> feather_ros2

# 2. Dependencies (MoveIt, ros2_control and its controllers, xacro, ...), as both package.xml files list them
cd ~/feather_ws
rosdep install --from-paths src --ignore-src -y

# 3. Build, then run MoveIt + RViz on simulated controllers
colcon build && source install/setup.bash
ros2 launch feather_moveit_config demo.launch.py
```

Give it a few seconds to load; then in RViz pick a planning group in the MotionPlanning panel, drag the goal marker,
then **Plan** and **Execute**. The
simulated controllers follow the trajectory exactly, so the robot model moves to the goal.

## The robot

A mobile base (three swerve wheels), a vertical torso lift, a two-axis neck, and two 7-joint arms, each with a
parallel gripper.

| Planning group | Joints |
|---|---|
| `left_arm`, `right_arm` | `Sp` shoulder pitch, `Sr` shoulder roll, `Sw` shoulder yaw, `Ep` elbow, `Ww` wrist yaw, `Wp` wrist pitch, `Wr` wrist roll (suffix `L` / `R`) |
| `torso` | `TvC`: the lift, prismatic, 0.6 m of travel |
| `head` | `NwC` neck yaw, `NpC` neck pitch |
| `arms` | both arms |
| `whole_body` | both arms, the torso and the head |

Each hand is an end effector of its arm. Link names come from the CAD model and name the part, not the joint that moves
it (the `_1` suffixes are CAD's), so each hand mounts on the last arm link, after the wrist roll `Wr`. The wheel joints and the gripper fingers are in the URDF but not planned for.

The simulated hardware runs one trajectory controller per arm, one for the torso and one for the head; a plan for
`arms` or `whole_body` is executed through several of them at once.

## ROS environment

For the simulation on one machine, the defaults work and nothing is needed. To see its topics from another machine,
both must use the same ROS domain and middleware. Add to `~/.bashrc` on each machine:

```bash
source /opt/ros/humble/setup.bash          # or jazzy
export ROS_DOMAIN_ID=42                     # any of 0-101; the same on every machine that should see each other
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
```

## Using it in your own setup

- **Just look at the model:** `ros2 launch feather_description view_robot.launch.py` shows the robot in RViz with a
  slider per joint.
- **Launch arguments** of `demo.launch.py`: `use_rviz` (default `true`), `use_sim_time` (default `false`, set it
  under a simulator) and `ros2_control_hardware_type`: `mock_components` (the default) or `isaac` for Isaac Sim, as
  MoveIt's Panda example does. `ros2 launch feather_moveit_config demo.launch.py --show-args` lists them. `isaac` needs
  `topic_based_ros2_control`: from apt on Humble (`ros-humble-topic-based-ros2-control`), built from source on Jazzy.
  Only `mock_components` is tested here.
- **Pieces on their own:** `move_group.launch.py` and `moveit_rviz.launch.py` start MoveIt and RViz alone, for use
  next to your own simulator's controllers.
- **Your own tools:** `feather_description/urdf/feather.urdf.xacro` is the robot alone (no ros2_control), with
  meshes as `package://` paths, for anything that reads URDF.
- **Editing the MoveIt config:** it is in MoveIt Setup Assistant's layout, so after
  `sudo apt install ros-$ROS_DISTRO-moveit-setup-assistant`,
  `ros2 launch feather_moveit_config setup_assistant.launch.py` opens it.

## Layout

Both packages follow common ROS 2 conventions: `feather_moveit_config` is laid out as MoveIt Setup Assistant writes
it (as in MoveIt's `panda_moveit_config`), and `feather_description` as a robot description package such as
Universal Robots' `ur_description`.

```
feather_description/
  urdf/feather.urdf.xacro        the robot
  meshes/visual/                 the CAD meshes, for display
  meshes/collision/              simplified copies for collision checking (deviation per mesh in its README)
  launch/view_robot.launch.py    the model in RViz with joint sliders
  rviz/view_robot.rviz
feather_moveit_config/
  config/                        SRDF, kinematics, joint limits, controllers, ros2_control, RViz layout
  launch/demo.launch.py          MoveIt + RViz on simulated controllers, every node written out
  launch/move_group.launch.py    MoveIt alone
  launch/moveit_rviz.launch.py   RViz with the MotionPlanning panel
  launch/setup_assistant.launch.py  opens the config in MoveIt Setup Assistant
  test/test_demo_launch.py       starts the demo, plans and executes a goal per arm
```

## Testing

`colcon test --packages-select feather_moveit_config` starts the demo headless and plans and executes a goal for each
arm. `./test.sh` runs the build, that test and the demo with RViz (under Xvfb) in clean official Humble and Jazzy
images (Docker needed; logs in `test/out/`).

## Terms

Confidential. See [NOTICE](NOTICE).

<!-- Generated from the Feather robot model, hardware v0.6.0. -->
# feather_moveit_config

MoveIt for the Feather robot (v0.6.0), in MoveIt Setup Assistant's layout: `ros2 launch feather_moveit_config
setup_assistant.launch.py` opens it for editing, after `sudo apt install ros-<distro>-moveit-setup-assistant` (`humble` or `jazzy`)
(rosdep doesn't install it: nothing here needs it to run).

```bash
ros2 launch feather_moveit_config demo.launch.py                                   # mock joints + RViz
ros2 launch feather_moveit_config demo.launch.py use_rviz:=false                   # headless
ros2 launch feather_moveit_config demo.launch.py ros2_control_hardware_type:=isaac use_sim_time:=true
```

`demo.launch.py` starts robot_state_publisher, ros2_control's controller manager, one spawner for the joint state
broadcaster and every controller below, move_group (`move_group.launch.py`) and RViz (`moveit_rviz.launch.py`).

**Isaac Sim is untested.** `ros2_control_hardware_type:=isaac` sends the joint commands on `/isaac_joint_commands` and
reads the joints from `/isaac_joint_states`, through `topic_based_ros2_control`. You provide the Isaac Sim scene: the
robot in it must publish `/isaac_joint_states` (`sensor_msgs/JointState`, with the URDF's joint names) and follow
`/isaac_joint_commands`. Install `topic_based_ros2_control` first: `ros-humble-topic-based-ros2-control` on Humble; on
Jazzy there is no package, so build it from source.

## Planning groups

Each group has a `home` state and its own trajectory controller, `<group>_controller`
(`control_msgs/FollowJointTrajectory` at `/<group>_controller/follow_joint_trajectory`). `whole_body` holds every
group below; MoveIt executes it through their controllers together.

| Group | Joints |
|---|---|
| `left_arm` | `SpL`, `SrL`, `SwL`, `EpL`, `WwL`, `WpL`, `WrL` |
| `right_arm` | `SpR`, `SrR`, `SwR`, `EpR`, `WwR`, `WpR`, `WrR` |
| `torso` | `TvC` |
| `head` | `NpC`, `NwC` |

End effectors:
- `left_hand`: on `left_wrist_pitch_link_1` (group `left_arm`)
- `right_hand`: on `right_wrist_pitch_link_1` (group `right_arm`)

## Where the numbers come from

- Position limits: the URDF's. Velocity and acceleration limits (`config/joint_limits.yaml`): Feather's controller
  limits for the robot, in the URDF's units (rad/s, rad/s², m/s, m/s²). Plans default to 10 % of them (the Setup Assistant's default).
- Collision matrix (`config/feather.srdf`): computed from the collision meshes (`feather_description/meshes/collision`). Pairs that touch at home or in at least 95 %
  of 10000 random states are disabled, as are adjacent links and the fingers of one hand; a pair counts as never in
  collision only if it never touches in the samples and, for links more than two joints apart, stays 10 cm apart.
- A trajectory succeeds when every joint is within 0.03 rad (the torso 5 mm) of its goal 0.5 s after its end.
- Simulated joints start at `config/initial_positions.yaml`: 0, or just inside the end of the range nearest 0
  (the torso at its top).
- Cartesian limits for Pilz (`config/pilz_cartesian_limits.yaml`): the Setup Assistant's defaults.

## Test

```bash
colcon test --packages-select feather_moveit_config && colcon test-result --verbose
```

starts the demo headless, waits for every controller to be active, and plans and executes a small goal for each arm,
the torso and the head through move_group, checking that `/joint_states` reaches it.

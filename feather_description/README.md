<!-- Generated from the Feather robot model, hardware v0.6.0. -->
# feather_description

The Feather robot (v0.6.0) as a URDF: `urdf/feather.urdf.xacro`, its meshes named by
`package://feather_description/meshes/...`. The root link is `base_footprint`.

```bash
ros2 launch feather_description view_robot.launch.py   # RViz, each joint on a slider
```

Link names come from the CAD export (hence the `_1` suffixes), and each link is named for its part, not for the
joint that moves it: the hand mounts on each arm's last link, after its wrist roll joint (`WrL`, `WrR`).

Joint position limits in the URDF are the robot's; its velocity and effort values are placeholders:
`feather_moveit_config/config/joint_limits.yaml` holds the real velocity and acceleration limits.

## Meshes

`meshes/visual/` holds the CAD meshes as they are, for display. `meshes/collision/` holds one shape per mesh, kept
small so collision checking and MoveIt's start-up stay fast:

- **Convex hull**: the links on the path from the root to each arm's base (the base and the torso). A hull contains
  every point of its part, so an arm is stopped at or before the real body. It also fills the part's hollows and
  recesses, by up to the deviation below, so some arm poses close to the body are refused although the parts don't
  touch. The hulls of the base and the column nest as the column runs down inside the base, so these links are not
  checked against each other (`reason="User"` in the SRDF).
- **Simplified**: every other mesh, at most 10000 triangles (vertices merged within a small cube, which keeps concave
  parts concave). It strays from its visual surface, inward or outward, by up to the deviation below, and thin walls
  of a part can merge.

The deviation is the symmetric Hausdorff distance, estimated from 50000 points sampled on each surface.

`feather_moveit_config` pads the robot by 6 mm (`default_robot_padding` in its `config/joint_limits.yaml`), the
arm links' largest deviation. The padding applies only against objects in the scene, and even there it is a margin,
not a bound: MoveIt pads a mesh by moving each vertex that far out from the mesh's centre, and the simplified meshes
are surfaces, not closed solids, so a padded mesh need not contain its part.

**No padding applies between arm links.** MoveIt checks self-collision on the unpadded meshes and the computed
collision matrix, so two arm links (of one arm, or one from each arm) can overlap by up to the sum of their deviations
below before self-collision reports it: about 11 mm in the worst case on this robot. On a robot, the SDK also refuses
arm motions that come within its margin of the torso or the base; nothing checks one arm against the other at run
time. The arm links are not hulled because they are not convex enough: their hulls would refuse close two-arm work.

| Mesh | Collision shape | Visual triangles | Collision triangles | Largest deviation (mm) |
|---|---|---|---|---|
| `base_link_hull.stl` | convex hull | 501404 | 2158 | 144.3 |
| `column_inner_link_1_hull.stl` | convex hull | 66654 | 332 | 72.9 |
| `column_outer_link_1_hull.stl` | convex hull | 324276 | 724 | 98.1 |
| `head_link_1.stl` | simplified | 73484 | 9855 | 1.8 |
| `left_arm_base_link_1.stl` | simplified | 121386 | 9436 | 3.7 |
| `left_elbow_link_1.stl` | simplified | 62864 | 8995 | 3.1 |
| `left_forearm_link_1.stl` | simplified | 103374 | 9874 | 5.7 |
| `left_gripper_tip_L_link_1.stl` | simplified | 44 | 44 | 1.2 |
| `left_gripper_tip_R_link_1.stl` | simplified | 44 | 44 | 1.1 |
| `left_shoulder_pitch_link_1.stl` | simplified | 92960 | 9924 | 4.4 |
| `left_shoulder_yaw_link_1.stl` | simplified | 55492 | 9163 | 3.7 |
| `left_upper_arm_link_1.stl` | simplified | 64326 | 9917 | 5.7 |
| `left_wrist_pitch_link_1.stl` | simplified | 22350 | 9812 | 1.9 |
| `left_wrist_yaw_link_1.stl` | simplified | 26942 | 9613 | 1.9 |
| `neck_base_link_1.stl` | simplified | 39194 | 9796 | 1.7 |
| `neck_link_1.stl` | simplified | 46082 | 9793 | 2.1 |
| `right_arm_base_link_1.stl` | simplified | 121386 | 9455 | 3.7 |
| `right_elbow_link_1.stl` | simplified | 63004 | 8984 | 3.2 |
| `right_forearm_link_1.stl` | simplified | 102990 | 9971 | 5.2 |
| `right_gripper_tip_L_link_1.stl` | simplified | 44 | 44 | 1.2 |
| `right_gripper_tip_R_link_1.stl` | simplified | 44 | 44 | 1.1 |
| `right_shoulder_pitch_link_1.stl` | simplified | 92960 | 9925 | 4.5 |
| `right_shoulder_yaw_link_1.stl` | simplified | 55492 | 9203 | 4.2 |
| `right_upper_arm_link_1.stl` | simplified | 64326 | 9891 | 5.7 |
| `right_wrist_pitch_link_1.stl` | simplified | 22350 | 9514 | 2.1 |
| `right_wrist_yaw_link_1.stl` | simplified | 26964 | 9866 | 2.0 |
| `steering_link_center_1.stl` | simplified | 59220 | 9712 | 2.8 |
| `steering_link_left_1.stl` | simplified | 59220 | 9743 | 2.9 |
| `steering_link_right_1.stl` | simplified | 59436 | 9726 | 2.6 |
| `wheel_link_center_1.stl` | simplified | 25614 | 9504 | 2.1 |
| `wheel_link_left_1.stl` | simplified | 25614 | 9585 | 2.1 |
| `wheel_link_right_1.stl` | simplified | 25614 | 9585 | 2.2 |

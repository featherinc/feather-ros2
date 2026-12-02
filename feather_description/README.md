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

`meshes/visual/` holds the CAD meshes as they are, for display. `meshes/collision/` holds each one simplified to at
most 10000 triangles (vertices merged within a small cube, which keeps concave parts concave), so collision checking
and MoveIt's start-up stay fast. Each strays from its visual surface, inward or outward, by up to the deviation below
(the symmetric Hausdorff distance, estimated from 50000 points sampled on each surface), and thin walls of a part can
merge.

`feather_moveit_config` pads the robot by 6 mm (`default_robot_padding` in its `config/joint_limits.yaml`), the
arm links' largest deviation. Treat it as a margin against objects in the scene, not a bound: MoveIt pads a mesh by
moving each vertex that far out from the mesh's centre, and these simplified meshes are surfaces, not closed solids,
so a padded mesh need not contain its part. Self-collision checks use the unpadded meshes and the computed collision
matrix.

| Mesh | Visual triangles | Collision triangles | Largest deviation (mm) |
|---|---|---|---|
| `base_link.stl` | 501404 | 9609 | 14.6 |
| `column_inner_link_1.stl` | 66654 | 9517 | 7.8 |
| `column_outer_link_1.stl` | 324276 | 9941 | 15.1 |
| `head_link_1.stl` | 73484 | 9855 | 1.8 |
| `left_arm_base_link_1.stl` | 121386 | 9436 | 3.7 |
| `left_elbow_link_1.stl` | 62864 | 8995 | 3.1 |
| `left_forearm_link_1.stl` | 103374 | 9874 | 5.7 |
| `left_gripper_tip_L_link_1.stl` | 44 | 44 | 1.2 |
| `left_gripper_tip_R_link_1.stl` | 44 | 44 | 1.1 |
| `left_shoulder_pitch_link_1.stl` | 92960 | 9924 | 4.4 |
| `left_shoulder_yaw_link_1.stl` | 55492 | 9163 | 3.7 |
| `left_upper_arm_link_1.stl` | 64326 | 9917 | 5.7 |
| `left_wrist_pitch_link_1.stl` | 22350 | 9812 | 1.9 |
| `left_wrist_yaw_link_1.stl` | 26942 | 9613 | 1.9 |
| `neck_base_link_1.stl` | 39194 | 9796 | 1.7 |
| `neck_link_1.stl` | 46082 | 9793 | 2.1 |
| `right_arm_base_link_1.stl` | 121386 | 9455 | 3.7 |
| `right_elbow_link_1.stl` | 63004 | 8984 | 3.2 |
| `right_forearm_link_1.stl` | 102990 | 9971 | 5.2 |
| `right_gripper_tip_L_link_1.stl` | 44 | 44 | 1.2 |
| `right_gripper_tip_R_link_1.stl` | 44 | 44 | 1.1 |
| `right_shoulder_pitch_link_1.stl` | 92960 | 9925 | 4.5 |
| `right_shoulder_yaw_link_1.stl` | 55492 | 9203 | 4.2 |
| `right_upper_arm_link_1.stl` | 64326 | 9891 | 5.7 |
| `right_wrist_pitch_link_1.stl` | 22350 | 9514 | 2.1 |
| `right_wrist_yaw_link_1.stl` | 26964 | 9866 | 2.0 |
| `steering_link_center_1.stl` | 59220 | 9712 | 2.8 |
| `steering_link_left_1.stl` | 59220 | 9743 | 2.9 |
| `steering_link_right_1.stl` | 59436 | 9726 | 2.6 |
| `wheel_link_center_1.stl` | 25614 | 9504 | 2.1 |
| `wheel_link_left_1.stl` | 25614 | 9585 | 2.1 |
| `wheel_link_right_1.stl` | 25614 | 9585 | 2.2 |

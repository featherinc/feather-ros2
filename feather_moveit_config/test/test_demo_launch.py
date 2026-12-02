# Generated from the Feather robot model, hardware v0.6.0.
"""demo.launch.py on the mock, headless: every controller comes up active, and move_group plans and executes a small
joint goal for each arm, the torso and the head, which /joint_states then reaches.
`colcon test --packages-select feather_moveit_config`."""
import time
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import launch
import launch_testing.actions
import pytest
import rclpy
import yaml
from ament_index_python.packages import get_package_share_directory
from controller_manager_msgs.srv import ListControllers
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints, JointConstraint, MoveItErrorCodes
from rclpy.action import ActionClient
from rclpy.qos import DurabilityPolicy, QoSProfile
from sensor_msgs.msg import JointState
from std_msgs.msg import String

SHARE = Path(get_package_share_directory("feather_moveit_config"))
GROUPS = ("left_arm", "right_arm", "torso", "head")
STEP = 0.1  # rad (the torso: m) each joint moves
REACHED = 0.01  # rad (m): how close /joint_states must come to the goal


@pytest.mark.launch_test
def generate_test_description():
    demo = IncludeLaunchDescription(PythonLaunchDescriptionSource(str(SHARE / "launch" / "demo.launch.py")),
                                    launch_arguments={"use_rviz": "false"}.items())
    return launch.LaunchDescription([demo, launch_testing.actions.ReadyToTest()])


class TestDemo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()
        cls.node = rclpy.create_node("feather_demo_test")

    @classmethod
    def tearDownClass(cls):
        cls.node.destroy_node()
        rclpy.shutdown()

    def wait(self, done, timeout, what):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if done():
                return
            rclpy.spin_once(self.node, timeout_sec=0.1)
        self.fail(f"{what} after {timeout:.0f} s")

    def test_each_group_plans_and_executes_a_goal(self, proc_info):
        node = self.node
        controllers = ["joint_state_broadcaster", *[f"{group}_controller" for group in GROUPS]]
        # The spawner exits 0 once it has activated every controller. Asked only then: on Humble with Fast DDS, the
        # controller manager aborts ("failed to send response") when a second client calls it while the spawner does.
        proc_info.assertWaitForShutdown(process="spawner", timeout=120)
        self.assertEqual(proc_info["spawner"].returncode, 0, "the spawner failed")
        lister = node.create_client(ListControllers, "/controller_manager/list_controllers")
        self.assertTrue(lister.wait_for_service(timeout_sec=10.0), "no /controller_manager/list_controllers")
        future = lister.call_async(ListControllers.Request())
        rclpy.spin_until_future_complete(node, future, timeout_sec=10.0)
        self.assertIsNotNone(future.result(), "no answer from /controller_manager/list_controllers")
        states = {c.name: c.state for c in future.result().controller}
        self.assertTrue(all(states.get(name) == "active" for name in controllers), f"controllers not all active: {states}")

        urdf = []
        node.create_subscription(String, "/robot_description", lambda m: urdf.append(m.data),
                                 QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
        latest = {}
        node.create_subscription(JointState, "/joint_states", lambda m: latest.update(zip(m.name, m.position)), 10)
        self.wait(lambda: urdf and latest, 30.0, "no /robot_description or /joint_states")
        limits = {j.get("name"): (float(j.find("limit").get("lower")), float(j.find("limit").get("upper")))
                  for j in ET.fromstring(urdf[0]).findall("joint") if j.get("type") in ("revolute", "prismatic")}

        move_group = ActionClient(node, MoveGroup, "/move_action")
        self.assertTrue(move_group.wait_for_server(timeout_sec=60.0), "no move_group action")
        config = yaml.safe_load((SHARE / "config" / "ros2_controllers.yaml").read_text())
        for group in GROUPS:
            joints = config[f"{group}_controller"]["ros__parameters"]["joints"]
            # Each joint STEP towards the middle of its range, so the goal is always inside it.
            goal_positions = {j: latest[j] + (STEP if latest[j] < sum(limits[j]) / 2 else -STEP) for j in joints}
            goal = MoveGroup.Goal()
            goal.request.group_name = group
            goal.request.num_planning_attempts = 5
            goal.request.allowed_planning_time = 10.0
            goal.request.max_velocity_scaling_factor = 1.0
            goal.request.max_acceleration_scaling_factor = 1.0
            goal.request.goal_constraints = [Constraints(joint_constraints=[
                JointConstraint(joint_name=j, position=q, tolerance_above=1e-3, tolerance_below=1e-3, weight=1.0)
                for j, q in goal_positions.items()])]
            goal.planning_options.plan_only = False
            sent = move_group.send_goal_async(goal)
            rclpy.spin_until_future_complete(node, sent, timeout_sec=10.0)
            self.assertTrue(sent.result() and sent.result().accepted, f"{group}: goal not accepted")
            result = sent.result().get_result_async()
            rclpy.spin_until_future_complete(node, result, timeout_sec=60.0)
            code = result.result().result.error_code.val if result.result() else None
            self.assertEqual(code, MoveItErrorCodes.SUCCESS, f"{group}: MoveIt error code {code}")
            self.wait(lambda: all(abs(latest[j] - q) < REACHED for j, q in goal_positions.items()), 5.0,
                      f"{group}: /joint_states didn't reach the goal")

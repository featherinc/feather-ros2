# Generated from the Feather robot model, hardware v0.6.0.
"""RViz with MoveIt's MotionPlanning panel (config/moveit.rviz), beside a running move_group.

    ros2 launch feather_moveit_config moveit_rviz.launch.py [use_sim_time:=true]
"""
import importlib.util
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

SHARE = Path(get_package_share_directory("feather_moveit_config"))


def _move_group_launch():
    """move_group.launch.py beside this file, for its `moveit_config()` and `robot_description()`."""
    spec = importlib.util.spec_from_file_location("feather_move_group", SHARE / "launch" / "move_group.launch.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def generate_launch_description():
    move_group = _move_group_launch()
    config = move_group.moveit_config()
    return LaunchDescription([
        DeclareLaunchArgument("ros2_control_hardware_type", default_value="mock_components",
                              choices=["mock_components", "isaac"],
                              description="The hardware in the URDF RViz loads (as demo.launch.py's)"),
        DeclareLaunchArgument("use_sim_time", default_value="false", choices=["true", "false"],
                              description="Use the simulator's /clock"),
        # The panel plans with the same model and planners as move_group, so it gets the same parameters.
        Node(package="rviz2", executable="rviz2", output="log", arguments=["-d", str(SHARE / "config" / "moveit.rviz")],
             parameters=[move_group.robot_description(LaunchConfiguration("ros2_control_hardware_type")),
                         config.robot_description_semantic, config.robot_description_kinematics,
                         config.planning_pipelines, config.joint_limits,
                         {"use_sim_time": LaunchConfiguration("use_sim_time")}]),
    ])

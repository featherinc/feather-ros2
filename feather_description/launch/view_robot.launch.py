# Generated from the Feather robot model, hardware v0.6.0.
"""The Feather robot in RViz, each joint on a slider (joint_state_publisher_gui), as UR's view_ur does.

    ros2 launch feather_description view_robot.launch.py
"""
from launch import LaunchDescription
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    share = FindPackageShare("feather_description")
    robot_description = {"robot_description": ParameterValue(Command([
        FindExecutable(name="xacro"), " ", PathJoinSubstitution([share, "urdf", "feather.urdf.xacro"])]),
        value_type=str)}
    return LaunchDescription([
        Node(package="robot_state_publisher", executable="robot_state_publisher", output="screen",
             parameters=[robot_description]),
        Node(package="joint_state_publisher_gui", executable="joint_state_publisher_gui"),
        Node(package="rviz2", executable="rviz2", output="log",
             arguments=["-d", PathJoinSubstitution([share, "rviz", "view_robot.rviz"])]),
    ])

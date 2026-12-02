# Generated from the Feather robot model, hardware v0.6.0.
"""Feather in MoveIt with simulated joints: robot_state_publisher, ros2_control's controller manager on the
`ros2_control_hardware_type` hardware, the joint state broadcaster and a trajectory controller per planning group,
move_group, and RViz with the MotionPlanning panel.

    ros2 launch feather_moveit_config demo.launch.py
    ros2 launch feather_moveit_config demo.launch.py use_rviz:=false
    ros2 launch feather_moveit_config demo.launch.py ros2_control_hardware_type:=isaac use_sim_time:=true
"""
from pathlib import Path

import yaml
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, RegisterEventHandler
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessStart
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, FindExecutable, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

SHARE = Path(get_package_share_directory("feather_moveit_config"))


def generate_launch_description():
    hardware = LaunchConfiguration("ros2_control_hardware_type")
    use_sim_time = LaunchConfiguration("use_sim_time")
    robot_description = {"robot_description": ParameterValue(Command([
        FindExecutable(name="xacro"), " ", str(SHARE / "config" / "feather.urdf.xacro"),
        " ros2_control_hardware_type:=", hardware]), value_type=str)}
    # The controllers MoveIt executes through, all started by one spawner.
    controllers = yaml.safe_load((SHARE / "config" / "moveit_controllers.yaml").read_text())
    names = ["joint_state_broadcaster", *controllers["moveit_simple_controller_manager"]["controller_names"]]

    controller_manager = Node(
        package="controller_manager", executable="ros2_control_node", output="screen",
        parameters=[robot_description, str(SHARE / "config" / "ros2_controllers.yaml"),
                    {"use_sim_time": use_sim_time}],
        # Humble reads robot_description as a parameter; Jazzy from robot_state_publisher's topic.
        remappings=[("~/robot_description", "/robot_description")],
    )
    spawner = Node(
        package="controller_manager", executable="spawner", output="screen",
        # The controllers' parameters through the spawner too: newer controller managers (Lyrical) no longer hand
        # their own parameters to the controllers they load.
        arguments=[*names, "--controller-manager", "/controller_manager", "--controller-manager-timeout", "60",
                   "--param-file", str(SHARE / "config" / "ros2_controllers.yaml")],
    )
    launch_args = {"ros2_control_hardware_type": hardware, "use_sim_time": use_sim_time}.items()
    return LaunchDescription([
        DeclareLaunchArgument("use_rviz", default_value="true", choices=["true", "false"],
                              description="Start RViz with the MotionPlanning panel"),
        DeclareLaunchArgument("ros2_control_hardware_type", default_value="mock_components",
                              choices=["mock_components", "isaac"],
                              description="mock_components: each joint follows its command; isaac: joints through "
                                          "Isaac Sim's /isaac_joint_commands and /isaac_joint_states"),
        DeclareLaunchArgument("use_sim_time", default_value="false", choices=["true", "false"],
                              description="Use the simulator's /clock"),
        Node(package="robot_state_publisher", executable="robot_state_publisher", output="screen",
             parameters=[robot_description, {"use_sim_time": use_sim_time}]),
        controller_manager,
        RegisterEventHandler(OnProcessStart(target_action=controller_manager, on_start=[spawner])),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(SHARE / "launch" / "move_group.launch.py")),
                                 launch_arguments=launch_args),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(SHARE / "launch" / "moveit_rviz.launch.py")),
                                 launch_arguments=launch_args, condition=IfCondition(LaunchConfiguration("use_rviz"))),
    ])

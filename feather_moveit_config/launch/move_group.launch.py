# Generated from the Feather robot model, hardware v0.6.0.
"""move_group for Feather: planning with OMPL (the default) and Pilz, executing through the ros2_control controllers
in config/moveit_controllers.yaml. Run on its own beside a robot or simulator that serves those controllers, or
through demo.launch.py.

    ros2 launch feather_moveit_config move_group.launch.py [use_sim_time:=true]
"""
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, FindExecutable, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from moveit_configs_utils import MoveItConfigsBuilder

SHARE = Path(get_package_share_directory("feather_moveit_config"))


def moveit_config():
    """The config's YAML as MoveIt's parameters (the SRDF, kinematics, joint and Cartesian limits, planners,
    controllers), through MoveIt's documented loader."""
    return (MoveItConfigsBuilder("feather", package_name="feather_moveit_config")
            .planning_pipelines(pipelines=["ompl", "pilz_industrial_motion_planner"], default_planning_pipeline="ompl")
            .to_moveit_configs())


def robot_description(hardware):
    """The URDF with its ros2_control block for `hardware`, expanded from config/feather.urdf.xacro at launch."""
    return {"robot_description": ParameterValue(Command([
        FindExecutable(name="xacro"), " ", str(SHARE / "config" / "feather.urdf.xacro"),
        " ros2_control_hardware_type:=", hardware]), value_type=str)}


def generate_launch_description():
    use_sim_time = LaunchConfiguration("use_sim_time")
    return LaunchDescription([
        DeclareLaunchArgument("ros2_control_hardware_type", default_value="mock_components",
                              choices=["mock_components", "isaac"],
                              description="The hardware in the URDF move_group loads (as demo.launch.py's)"),
        DeclareLaunchArgument("use_sim_time", default_value="false", choices=["true", "false"],
                              description="Use the simulator's /clock"),
        Node(package="moveit_ros_move_group", executable="move_group", output="screen",
             parameters=[moveit_config().to_dict(), robot_description(LaunchConfiguration("ros2_control_hardware_type")),
                         {"use_sim_time": use_sim_time, "publish_robot_description_semantic": True}]),
    ])

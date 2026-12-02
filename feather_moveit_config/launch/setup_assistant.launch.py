# Generated from the Feather robot model, hardware v0.6.0.
"""MoveIt Setup Assistant on this package, to edit the config (`sudo apt install ros-$ROS_DISTRO-moveit-setup-assistant`).

    ros2 launch feather_moveit_config setup_assistant.launch.py
"""
from moveit_configs_utils import MoveItConfigsBuilder
from moveit_configs_utils.launches import generate_setup_assistant_launch


def generate_launch_description():
    moveit_config = MoveItConfigsBuilder("feather", package_name="feather_moveit_config").to_moveit_configs()
    return generate_setup_assistant_launch(moveit_config)

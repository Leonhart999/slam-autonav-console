"""Ultra-lightweight SIL launch for low-memory environments (core motion, safety, perception, power, faults only)."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    bringup = Path(get_package_share_directory("quadruped_bringup"))
    config = str(bringup / "config" / "quadruped_0_8_0.yaml")
    dynamic_power = LaunchConfiguration("dynamic_power")
    time_scale = LaunchConfiguration("time_scale")

    return LaunchDescription([
        DeclareLaunchArgument("dynamic_power", default_value="true"),
        DeclareLaunchArgument("time_scale", default_value="20.0"),
        Node(package="quadruped_simulation", executable="sil_node", output="screen", parameters=[config]),
        Node(package="quadruped_state_estimation", executable="estimator_node", output="screen", parameters=[config]),
        Node(package="quadruped_perception", executable="perception_node", output="screen", parameters=[config]),
        Node(
            package="quadruped_power",
            executable="power_node",
            output="screen",
            parameters=[config, {"dynamic_mode": dynamic_power, "time_scale": time_scale}],
        ),
        Node(package="quadruped_sensor_health", executable="sensor_health_node", output="screen", parameters=[config]),
        Node(package="quadruped_safety", executable="safety_node", output="screen", parameters=[config]),
        Node(package="quadruped_control", executable="control_node", output="screen", parameters=[config]),
        Node(package="quadruped_fault_injection", executable="fault_node", output="screen"),
    ])

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    bringup = Path(get_package_share_directory("quadruped_bringup"))
    description = Path(get_package_share_directory("quadruped_description"))
    config = str(bringup / "config" / "quadruped_0_8_0.yaml")
    rviz = LaunchConfiguration("rviz")
    description_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(description / "launch" / "description.launch.py")),
        launch_arguments={"rviz": rviz}.items(),
    )
    return LaunchDescription([
        DeclareLaunchArgument("rviz", default_value="true"),
        description_launch,
        Node(
            package="tf2_ros", executable="static_transform_publisher",
            name="quadruped_world_to_odom",
            arguments=[
                "--x", "0", "--y", "0", "--z", "0",
                "--roll", "0", "--pitch", "0", "--yaw", "0",
                "--frame-id", "world", "--child-frame-id", "odom",
            ],
            output="screen",
        ),
        Node(package="quadruped_simulation", executable="sil_node", output="screen", parameters=[config]),
        Node(package="quadruped_state_estimation", executable="estimator_node", output="screen", parameters=[config]),
        Node(package="quadruped_perception", executable="perception_node", output="screen", parameters=[config]),
        Node(package="quadruped_control", executable="diagnostics_node", output="screen", parameters=[config]),
        Node(package="quadruped_actuator", executable="actuator_node", output="screen", parameters=[config]),
        Node(package="quadruped_power", executable="power_node", output="screen", parameters=[config]),
        Node(package="quadruped_communication", executable="communication_node", output="screen", parameters=[config]),
        Node(package="quadruped_hmi", executable="hmi_node", output="screen", parameters=[config]),
        Node(package="quadruped_reliability", executable="reliability_node", output="screen", parameters=[config]),
        Node(package="quadruped_sensor_health", executable="sensor_health_node", output="screen", parameters=[config]),
        Node(package="quadruped_safety", executable="safety_node", output="screen", parameters=[config]),
        Node(package="quadruped_control", executable="control_node", output="screen", parameters=[config]),
        Node(package="quadruped_fault_injection", executable="fault_node", output="screen"),
    ])

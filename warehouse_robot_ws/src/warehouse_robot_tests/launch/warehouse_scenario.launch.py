"""Launch the complete headless Nav2 stack and YAML scenario runner."""

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import os


def generate_launch_description():
    bringup = get_package_share_directory('warehouse_robot_bringup')
    nav2_launch = os.path.join(bringup, 'launch', 'warehouse_nav2.launch.py')
    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(nav2_launch),
            launch_arguments={'rviz': 'false', 'panel': 'false'}.items(),
        ),
        Node(
            package='warehouse_robot_tests',
            executable='scenario_runner',
            name='warehouse_scenario_runner',
            output='screen',
        ),
    ])

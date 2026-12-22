"""Launch the course MVP together with RViz and the operator panel."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    bringup_share = get_package_share_directory('warehouse_robot_bringup')
    visualization_share = get_package_share_directory(
        'warehouse_robot_visualization'
    )
    core_launch = os.path.join(
        bringup_share, 'launch', 'warehouse_mvp.launch.py'
    )
    rviz_config = os.path.join(
        visualization_share, 'rviz', 'warehouse_course.rviz'
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'rviz', default_value='true', description='Start RViz2'
        ),
        DeclareLaunchArgument(
            'panel', default_value='true', description='Start operator panel'
        ),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(core_launch)),
        Node(
            package='warehouse_robot_visualization',
            executable='warehouse_visualizer',
            name='warehouse_visualizer',
            output='screen',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            name='warehouse_rviz',
            arguments=['-d', rviz_config],
            output='screen',
            condition=IfCondition(LaunchConfiguration('rviz')),
        ),
        Node(
            package='warehouse_robot_visualization',
            executable='operator_panel',
            name='warehouse_operator_panel',
            output='screen',
            condition=IfCondition(LaunchConfiguration('panel')),
        ),
    ])

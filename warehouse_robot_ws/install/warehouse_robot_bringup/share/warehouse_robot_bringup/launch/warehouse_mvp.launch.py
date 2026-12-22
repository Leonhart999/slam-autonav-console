"""Launch the lightweight headless warehouse robot MVP (low-memory mode)."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = get_package_share_directory('warehouse_robot_bringup')
    parameters = os.path.join(share, 'config', 'mvp.yaml')
    scenario = LaunchConfiguration('scenario')
    dynamic_obstacle = LaunchConfiguration('dynamic_obstacle')
    transport_faults = LaunchConfiguration('transport_faults')
    return LaunchDescription([
        DeclareLaunchArgument('scenario', default_value='mixed_traffic'),
        DeclareLaunchArgument('dynamic_obstacle', default_value='true'),
        DeclareLaunchArgument('transport_faults', default_value='true'),
        Node(
            package='warehouse_robot_fault_injection',
            executable='fault_injector_node',
            name='fault_injector',
            output='screen',
        ),
        GroupAction(
            condition=IfCondition(transport_faults),
            actions=[
                Node(
                    package='warehouse_robot_transport_faults',
                    executable='transport_fault_node',
                    name='warehouse_transport_faults',
                    output='screen',
                ),
                Node(
                    package='warehouse_robot_simulation',
                    executable='simulation_node',
                    name='warehouse_simulation',
                    parameters=[
                        parameters,
                        {
                            'scenario_name': scenario,
                            'dynamic_obstacle_enabled': dynamic_obstacle,
                            'map_topic': '/warehouse/map',
                        },
                    ],
                    remappings=[
                        ('/scan', '/warehouse/raw/scan'),
                        ('/odom', '/warehouse/raw/odom'),
                        ('/battery_state', '/warehouse/raw/battery_state'),
                        ('/imu/data', '/warehouse/raw/imu/data'),
                    ],
                    output='screen',
                ),
            ],
        ),
        Node(
            package='warehouse_robot_simulation',
            executable='simulation_node',
            name='warehouse_simulation',
            parameters=[
                parameters,
                {
                    'scenario_name': scenario,
                    'dynamic_obstacle_enabled': dynamic_obstacle,
                    'map_topic': '/warehouse/map',
                },
            ],
            output='screen',
            condition=UnlessCondition(transport_faults),
        ),
        Node(
            package='warehouse_robot_visualization',
            executable='warehouse_visualizer',
            name='warehouse_visualizer',
            parameters=[{'scenario_name': scenario, 'publish_nav_map': True}],
            output='screen',
        ),
        Node(
            package='warehouse_robot_safety',
            executable='safety_node',
            name='safety_supervisor',
            parameters=[parameters],
            output='screen',
        ),
        Node(
            package='warehouse_robot_mission',
            executable='mission_node',
            name='warehouse_mission',
            parameters=[parameters],
            output='screen',
        ),
        Node(
            package='warehouse_robot_metrics',
            executable='metrics_node',
            name='warehouse_metrics',
            output='screen',
        ),
    ])

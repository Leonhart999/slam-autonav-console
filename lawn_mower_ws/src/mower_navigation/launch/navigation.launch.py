"""Launch the Nav2 servers used by the mower mission backend."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    default_params = os.path.join(
        get_package_share_directory('mower_navigation'),
        'config',
        'nav2_params.yaml',
    )
    params = LaunchConfiguration('params_file')
    use_sim_time = ParameterValue(
        LaunchConfiguration('use_sim_time'), value_type=bool
    )
    common = [params, {'use_sim_time': use_sim_time}]
    nodes = [
        Node(
            package='nav2_controller',
            executable='controller_server',
            name='controller_server',
            parameters=common,
            remappings=[('/cmd_vel', '/cmd_vel_nav')],
            output='screen',
        ),
        Node(
            package='nav2_planner',
            executable='planner_server',
            name='planner_server',
            parameters=common,
            output='screen',
        ),
        Node(
            package='nav2_behaviors',
            executable='behavior_server',
            name='behavior_server',
            parameters=common,
            remappings=[('/cmd_vel', '/cmd_vel_nav')],
            output='screen',
        ),
        Node(
            package='nav2_bt_navigator',
            executable='bt_navigator',
            name='bt_navigator',
            parameters=common,
            output='screen',
        ),
        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='mower_navigation_lifecycle_manager',
            parameters=[{
                'use_sim_time': use_sim_time,
                'autostart': True,
                'node_names': [
                    'controller_server',
                    'planner_server',
                    'behavior_server',
                    'bt_navigator',
                ],
            }],
            output='screen',
        ),
    ]
    return LaunchDescription([
        DeclareLaunchArgument(
            'params_file',
            default_value=default_params,
            description='Absolute Nav2 parameter file',
        ),
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        *nodes,
    ])

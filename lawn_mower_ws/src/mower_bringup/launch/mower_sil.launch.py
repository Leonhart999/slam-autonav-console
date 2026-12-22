"""Launch the deterministic smart mower SIL foundation."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (
    Command,
    LaunchConfiguration,
    PathJoinSubstitution,
    PythonExpression,
)
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    default_config = os.path.join(
        get_package_share_directory('mower_bringup'),
        'config',
        'mower_sil.yaml',
    )
    rviz_config = os.path.join(
        get_package_share_directory('mower_visualization'),
        'rviz',
        'mower_course.rviz',
    )
    xacro_file = os.path.join(
        get_package_share_directory('mower_description'),
        'urdf',
        'smart_mower.urdf.xacro',
    )
    config = LaunchConfiguration('config')
    mower_model = LaunchConfiguration('mower_model')
    profile_config = PathJoinSubstitution([
        get_package_share_directory('mower_bringup'),
        'config',
        PythonExpression(["'", mower_model, "' + '.yaml'"]),
    ])
    common_parameters = [config, profile_config]
    return LaunchDescription([
        DeclareLaunchArgument(
            'config',
            default_value=default_config,
            description='Absolute path to the mower SIL parameter file',
        ),
        DeclareLaunchArgument(
            'mower_model',
            default_value='generic',
            choices=['generic', 'orion_x7', 'orion_x7_research'],
            description='Hardware product profile',
        ),
        DeclareLaunchArgument(
            'rviz',
            default_value='true',
            description='Start the RViz2 teaching view',
        ),
        DeclareLaunchArgument(
            'panel',
            default_value='true',
            description='Start the Chinese mowing task panel',
        ),
        DeclareLaunchArgument(
            'sensors',
            default_value='true',
            description='Start SIL camera, lidar and ultrasonic sensors',
        ),
        DeclareLaunchArgument(
            'camera',
            default_value='true',
            description='Publish the deterministic SIL camera stream',
        ),
        DeclareLaunchArgument(
            'voice',
            default_value='true',
            description='Start offline mower voice announcements',
        ),
        DeclareLaunchArgument(
            'voice_backend',
            default_value='wav',
            description='Voice backend: wav for desktop or log for CI',
        ),
        DeclareLaunchArgument(
            'navigation',
            default_value='true',
            description='Start the map and dynamic obstacle manager',
        ),
        DeclareLaunchArgument(
            'navigation_backend',
            default_value='nav2',
            description='Mission navigation backend: nav2 or deterministic',
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='mower_robot_state_publisher',
            parameters=[{
                'robot_description': ParameterValue(
                    Command([
                        'xacro ', xacro_file,
                        ' product_profile:=', mower_model,
                    ]),
                    value_type=str,
                ),
            }],
            output='screen',
        ),
        Node(
            package='mower_simulation',
            executable='simulation_node',
            name='mower_simulation',
            parameters=common_parameters,
            output='screen',
        ),
        Node(
            package='mower_coverage_planner',
            executable='coverage_planner_node',
            name='mower_coverage_planner',
            parameters=common_parameters,
            output='screen',
        ),
        Node(
            package='mower_safety',
            executable='safety_node',
            name='mower_safety',
            parameters=[
                *common_parameters,
                {
                    'proximity_enabled': ParameterValue(
                        LaunchConfiguration('sensors'),
                        value_type=bool,
                    ),
                },
            ],
            output='screen',
        ),
        Node(
            package='mower_sensors',
            executable='sensor_node',
            name='mower_sensors',
            parameters=[
                *common_parameters,
                {
                    'camera_enabled': ParameterValue(
                        LaunchConfiguration('camera'),
                        value_type=bool,
                    ),
                },
            ],
            output='screen',
            condition=IfCondition(LaunchConfiguration('sensors')),
        ),
        Node(
            package='mower_perception',
            executable='proximity_node',
            name='mower_perception',
            parameters=common_parameters,
            output='screen',
            condition=IfCondition(LaunchConfiguration('sensors')),
        ),
        Node(
            package='mower_mission',
            executable='mission_node',
            name='mower_mission',
            parameters=[*common_parameters, {
                'navigation_backend': LaunchConfiguration(
                    'navigation_backend'
                ),
            }],
            output='screen',
        ),
        Node(
            package='mower_navigation',
            executable='navigation_world_node',
            name='mower_navigation_world',
            parameters=common_parameters,
            output='screen',
            condition=IfCondition(LaunchConfiguration('navigation')),
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(
                get_package_share_directory('mower_navigation'),
                'launch',
                'navigation.launch.py',
            )),
            launch_arguments={'use_sim_time': 'false'}.items(),
            condition=IfCondition(PythonExpression([
                "'", LaunchConfiguration('navigation'), "' == 'true' and '",
                LaunchConfiguration('navigation_backend'), "' == 'nav2'",
            ])),
        ),
        Node(
            package='mower_metrics',
            executable='metrics_node',
            name='mower_metrics',
            parameters=common_parameters,
            output='screen',
        ),
        Node(
            package='mower_voice',
            executable='voice_node',
            name='mower_voice',
            parameters=[
                *common_parameters,
                {'backend': LaunchConfiguration('voice_backend')},
            ],
            output='screen',
            condition=IfCondition(LaunchConfiguration('voice')),
        ),
        Node(
            package='mower_visualization',
            executable='visualization_node',
            name='mower_visualization',
            parameters=common_parameters,
            output='screen',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            name='mower_rviz',
            arguments=['-d', rviz_config],
            output='screen',
            condition=IfCondition(LaunchConfiguration('rviz')),
        ),
        Node(
            package='mower_visualization',
            executable='operator_panel',
            name='mower_task_panel',
            output='screen',
            condition=IfCondition(LaunchConfiguration('panel')),
        ),
    ])

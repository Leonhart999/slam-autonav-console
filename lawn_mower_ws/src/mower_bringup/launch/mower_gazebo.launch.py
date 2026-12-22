"""Launch the 3D Gazebo mower with the standard mission stack."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    OpaqueFunction,
)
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


def _world_path(value):
    if (
        os.path.isabs(value)
        or os.path.sep in value
        or value.endswith('.world')
    ):
        candidate = os.path.abspath(value)
    else:
        candidate = os.path.join(
            get_package_share_directory('mower_gazebo'),
            'worlds',
            f'{value}.world',
        )
    if not os.path.isfile(candidate):
        raise RuntimeError(f'Gazebo world does not exist: {candidate}')
    return candidate


def _launch_setup(context):
    config = LaunchConfiguration('config')
    mower_model = LaunchConfiguration('mower_model')
    profile_config = PathJoinSubstitution([
        get_package_share_directory('mower_bringup'),
        'config',
        PythonExpression(["'", mower_model, "' + '.yaml'"]),
    ])
    world = _world_path(LaunchConfiguration('world').perform(context))
    xacro_file = os.path.join(
        get_package_share_directory('mower_description'),
        'urdf',
        'smart_mower.urdf.xacro',
    )
    rviz_config = os.path.join(
        get_package_share_directory('mower_visualization'),
        'rviz',
        'mower_course.rviz',
    )
    nav2_params = os.path.join(
        get_package_share_directory('mower_navigation'),
        'config',
        'nav2_params.yaml',
    )
    description = ParameterValue(
        Command([
            'xacro ', xacro_file, ' gazebo:=true product_profile:=',
            mower_model,
        ]),
        value_type=str,
    )
    common_parameters = [config, profile_config, {'use_sim_time': True}]

    actions = [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(
                get_package_share_directory('gazebo_ros'),
                'launch',
                'gazebo.launch.py',
            )),
            launch_arguments={
                'world': world,
                'gui': LaunchConfiguration('gui'),
                'server_required': 'true',
            }.items(),
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='mower_robot_state_publisher',
            parameters=[{
                'robot_description': description,
                'use_sim_time': True,
            }],
            output='screen',
        ),
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=[
                '-topic', 'robot_description',
                '-entity', 'smart_mower',
                '-x', '-3.5', '-y', '-2.5', '-z', '0.01',
            ],
            output='screen',
        ),
        Node(
            package='mower_simulation',
            executable='simulation_node',
            name='mower_simulation',
            parameters=[
                config,
                profile_config,
                {
                    'use_sim_time': True,
                    'external_odometry': True,
                    'external_odometry_topic': '/gazebo/odom',
                },
            ],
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
            parameters=common_parameters,
            output='screen',
        ),
        Node(
            package='mower_perception',
            executable='proximity_node',
            name='mower_perception',
            parameters=[
                config,
                {
                    'use_sim_time': True,
                    'ultrasonic_enabled': False,
                },
            ],
            output='screen',
        ),
        Node(
            package='mower_mission',
            executable='mission_node',
            name='mower_mission',
            parameters=[
                *common_parameters,
                {
                    'navigation_backend': LaunchConfiguration(
                        'navigation_backend'
                    ),
                },
            ],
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
            launch_arguments={
                'params_file': nav2_params,
                'use_sim_time': 'true',
            }.items(),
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
                config,
                {
                    'use_sim_time': True,
                    'backend': LaunchConfiguration('voice_backend'),
                },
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
            parameters=[{'use_sim_time': True}],
            output='screen',
            condition=IfCondition(LaunchConfiguration('rviz')),
        ),
        Node(
            package='mower_visualization',
            executable='operator_panel',
            name='mower_task_panel',
            parameters=[{'use_sim_time': True}],
            output='screen',
            condition=IfCondition(LaunchConfiguration('panel')),
        ),
    ]
    if mower_model.perform(context) == 'orion_x7':
        actions.append(Node(
            package='mower_sensors',
            executable='sensor_node',
            name='mower_sensors',
            parameters=common_parameters,
            output='screen',
        ))
    return actions


def generate_launch_description():
    default_config = os.path.join(
        get_package_share_directory('mower_bringup'),
        'config',
        'mower_sil.yaml',
    )
    return LaunchDescription([
        DeclareLaunchArgument(
            'config',
            default_value=default_config,
            description='Absolute path to the mower parameter file',
        ),
        DeclareLaunchArgument(
            'mower_model',
            default_value='generic',
            choices=['generic', 'orion_x7', 'orion_x7_research'],
            description='Hardware product profile',
        ),
        DeclareLaunchArgument(
            'world',
            default_value='simple_lawn',
            description='mower_gazebo world name or absolute .world path',
        ),
        DeclareLaunchArgument(
            'gui', default_value='true', description='Start Gazebo GUI'
        ),
        DeclareLaunchArgument(
            'rviz', default_value='true', description='Start RViz2'
        ),
        DeclareLaunchArgument(
            'panel', default_value='true', description='Start task panel'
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
            description='Start map and dynamic obstacle manager',
        ),
        DeclareLaunchArgument(
            'navigation_backend',
            default_value='nav2',
            description='Mission navigation backend: nav2 or deterministic',
        ),
        OpaqueFunction(function=_launch_setup),
    ])

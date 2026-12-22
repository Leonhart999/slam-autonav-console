"""Unified 0.4 development entry point with explicit runtime profiles."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    OpaqueFunction,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

from warehouse_robot_hardware.profile import load_profile


def _launch_mode(context):
    mode = LaunchConfiguration('mode').perform(context)
    profile_argument = LaunchConfiguration('hardware_profile').perform(context)
    hardware_share = get_package_share_directory('warehouse_robot_hardware')
    profiles = {
        'sil': 'sil.yaml',
        'gazebo': 'gazebo.yaml',
        'hardware': 'hardware_reference.yaml',
    }
    if mode not in profiles:
        raise RuntimeError(
            f'unsupported mode {mode}; allowed: {", ".join(profiles)}'
        )
    profile_path = profile_argument or os.path.join(
        hardware_share, 'config', 'profiles', profiles[mode]
    )
    profile = load_profile(profile_path)
    if profile.mode != mode:
        raise RuntimeError(
            f'profile {profile.profile_name} is for {profile.mode}, not {mode}'
        )
    if not profile.available:
        raise RuntimeError(
            f'{mode} mode is planned but unavailable in this build; '
            f'profile={profile.profile_name}'
        )
    if mode != 'sil':
        raise RuntimeError(f'{mode} adapter has not been implemented yet')

    bringup_share = get_package_share_directory('warehouse_robot_bringup')
    nav2_launch = os.path.join(
        bringup_share, 'launch', 'warehouse_nav2.launch.py'
    )
    configuration_files = [
        os.path.join(bringup_share, 'config', 'mvp.yaml'),
        os.path.join(bringup_share, 'config', 'nav2.yaml'),
        os.path.join(
            bringup_share,
            'maps',
            'warehouse_v2',
            'metadata.yaml',
        ),
    ]
    return [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(nav2_launch),
            launch_arguments={
                'rviz': LaunchConfiguration('rviz'),
                'panel': LaunchConfiguration('panel'),
                'scenario': LaunchConfiguration('scenario'),
                'dynamic_obstacle': LaunchConfiguration('dynamic_obstacle'),
                'transport_faults': LaunchConfiguration('transport_faults'),
                'enable_training': LaunchConfiguration('enable_training'),
                'require_hardware': 'true',
            }.items(),
        ),
        Node(
            package='warehouse_robot_hardware',
            executable='hardware_status_node',
            name='warehouse_hardware_status',
            parameters=[{'mode': mode, 'profile_file': profile_path}],
            output='screen',
        ),
        Node(
            package='warehouse_robot_diagnostics',
            executable='diagnostics_node',
            name='warehouse_diagnostics',
            parameters=[{
                'workspace_root': os.getcwd(),
                'profile_file': profile_path,
                'configuration_files': configuration_files,
            }],
            output='screen',
        ),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'mode',
            default_value='sil',
            description='Runtime mode: sil, gazebo or hardware',
        ),
        DeclareLaunchArgument(
            'hardware_profile',
            default_value='',
            description='Optional absolute profile YAML path',
        ),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('panel', default_value='true'),
        DeclareLaunchArgument('scenario', default_value='mixed_traffic'),
        DeclareLaunchArgument('dynamic_obstacle', default_value='true'),
        DeclareLaunchArgument('transport_faults', default_value='true'),
        DeclareLaunchArgument('enable_training', default_value='true'),
        OpaqueFunction(function=_launch_mode),
    ])

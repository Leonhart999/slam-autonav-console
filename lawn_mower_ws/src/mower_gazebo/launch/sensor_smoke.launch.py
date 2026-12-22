"""Start the Gazebo lawn and spawn the sensor-equipped mower only."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    world = os.path.join(
        get_package_share_directory('mower_gazebo'),
        'worlds',
        'simple_lawn.world',
    )
    xacro_file = os.path.join(
        get_package_share_directory('mower_description'),
        'urdf',
        'smart_mower.urdf.xacro',
    )
    description = ParameterValue(
        Command(['xacro ', xacro_file, ' gazebo:=true']),
        value_type=str,
    )
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('gazebo_ros'),
            'launch',
            'gazebo.launch.py',
        )),
        launch_arguments={
            'world': world,
            'gui': LaunchConfiguration('gui'),
        }.items(),
    )
    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        gazebo,
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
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
                '-x', '-3.6', '-y', '-2.6', '-z', '0.01',
            ],
            output='screen',
        ),
    ])

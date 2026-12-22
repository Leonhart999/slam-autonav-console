"""Publish the smart mower URDF and fixed sensor transforms."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch.substitutions import Command, LaunchConfiguration


def generate_launch_description():
    xacro_file = os.path.join(
        get_package_share_directory('mower_description'),
        'urdf',
        'smart_mower.urdf.xacro',
    )
    return LaunchDescription([
        DeclareLaunchArgument(
            'mower_model',
            default_value='generic',
            choices=['generic', 'orion_x7', 'orion_x7_research'],
            description='Hardware product profile',
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='mower_robot_state_publisher',
            parameters=[{
                'robot_description': ParameterValue(
                    Command([
                        'xacro ', xacro_file,
                        ' product_profile:=',
                        LaunchConfiguration('mower_model'),
                    ]),
                    value_type=str,
                ),
            }],
            output='screen',
        ),
    ])

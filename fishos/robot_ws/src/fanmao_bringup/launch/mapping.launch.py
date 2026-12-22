"""Run fishbot_nav's model, odometry TF and Cartographer on the host."""
import os
from pathlib import Path
from fanmao_bringup.paths import runtime_root
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import RegisterEventHandler, EmitEvent
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch_ros.actions import Node


def generate_launch_description():
    model = Path(get_package_share_directory('fishbot_description')) / 'urdf/fishbot.urdf'
    config = os.environ['FISHBOT_CARTOGRAPHER_CONFIG']
    processes = [
        Node(package='fishbot_bringup', executable='odom2tf', name='odom2tf', output='screen'),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             name='robot_state_publisher', output='screen',
             parameters=[{'robot_description': model.read_text(), 'use_sim_time': False}]),
        Node(package='cartographer_ros', executable='cartographer_node',
             name='cartographer_node', output='screen', parameters=[{'use_sim_time': False}],
             arguments=['-configuration_directory', config,
                        '-configuration_basename', 'fishbot_2d.lua']),
        Node(package='cartographer_ros', executable='cartographer_occupancy_grid_node',
             name='cartographer_occupancy_grid_node', output='screen',
             parameters=[{'use_sim_time': False}],
             arguments=['-resolution', '0.05', '-publish_period_sec', '1.0']),
    ]
    handlers = [RegisterEventHandler(OnProcessExit(
        target_action=action,
        on_exit=[EmitEvent(event=Shutdown(reason='Mapping process exited'))],
    )) for action in processes]
    return LaunchDescription(handlers + processes)

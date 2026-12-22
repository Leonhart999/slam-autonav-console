"""Fixed-map localization only; no planners, controllers or velocity publishers."""
from pathlib import Path
from fanmao_bringup.paths import runtime_root

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, EmitEvent, ExecuteProcess, RegisterEventHandler
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    root = runtime_root()
    model = Path(get_package_share_directory('fishbot_description')) / 'urdf/fishbot.urdf'
    processes = [
        Node(package='fishbot_bringup', executable='odom2tf', name='odom2tf', output='screen'),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             name='robot_state_publisher', output='screen',
             parameters=[{'robot_description': model.read_text(), 'use_sim_time': False}]),
        Node(package='nav2_map_server', executable='map_server', name='map_server',
             output='screen', parameters=[{
                 'use_sim_time': False, 'frame_id': 'map', 'topic_name': 'map',
                 'yaml_filename': ParameterValue(LaunchConfiguration('map'), value_type=str)}]),
        Node(package='nav2_amcl', executable='amcl', name='amcl', output='screen',
             parameters=[str(root / 'config/fishbot-localization.yaml')]),
        Node(package='nav2_lifecycle_manager', executable='lifecycle_manager',
             name='lifecycle_manager_localization', output='screen', parameters=[{
                 'use_sim_time': False, 'autostart': True,
                 'node_names': ['map_server', 'amcl']}]),
        # AMCL can initialize before map->odom exists. Only wait for odom TF
        # on its input; the display/navigation relays require both frames.
        ExecuteProcess(
            cmd=['/usr/bin/python3', str(root / 'scripts/navigation/scan_ready.py'),
                 '--ros-args', '-r', '__node:=localization_scan_input',
                 '-p', 'output_topic:=/fishos/scan_localization',
                 '-p', 'target_frames:=[odom]'],
            output='screen'),
        ExecuteProcess(
            cmd=['/usr/bin/python3', str(root / 'scripts/navigation/scan_ready.py'),
                 '--ros-args', '-r', '__node:=localization_scan_ready',
                 '-p', 'output_topic:=/fishos/scan_display'],
            output='screen'),
    ]
    handlers = [RegisterEventHandler(OnProcessExit(
        target_action=process,
        on_exit=[EmitEvent(event=Shutdown(reason='Localization process exited'))],
    )) for process in processes]
    return LaunchDescription([
        DeclareLaunchArgument('map', description='Saved occupancy map YAML'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('auto_localize', default_value='false',
                              description='Try global localization without moving; verify pose before navigation'),
        *handlers, *processes,
        ExecuteProcess(
            cmd=['/usr/bin/python3', str(root / 'scripts/localization/relocalize.py'),
                 '--wait-active'],
            condition=IfCondition(LaunchConfiguration('auto_localize')),
            output='screen'),
        Node(package='rviz2', executable='rviz2', name='rviz2', output='screen',
             condition=IfCondition(LaunchConfiguration('rviz')),
             arguments=['-d', str(root / 'config/fishbot-localization.rviz')],
             parameters=[{'use_sim_time': False}]),
    ])

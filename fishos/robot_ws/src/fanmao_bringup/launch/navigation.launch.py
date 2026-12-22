"""Navigation added to an already running FishOS localization session."""
from pathlib import Path
from fanmao_bringup.paths import runtime_root
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, EmitEvent, ExecuteProcess, RegisterEventHandler
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    root = runtime_root()
    params = str(root / 'config/fishbot-navigation.yaml')
    bt = str(root / 'config/navigate-to-region.xml')
    keepout_mask = LaunchConfiguration('keepout_mask')
    speed_mask = LaunchConfiguration('speed_mask')
    processes = [
        Node(package='nav2_controller', executable='controller_server', name='controller_server',
             output='screen', parameters=[params], remappings=[('cmd_vel', '/fishos/cmd_vel_nav')]),
        Node(package='nav2_planner', executable='planner_server', name='planner_server',
             output='screen', parameters=[params]),
        Node(package='nav2_behaviors', executable='behavior_server', name='behavior_server',
             output='screen', parameters=[params], remappings=[('cmd_vel', '/fishos/cmd_vel_nav')]),
        Node(package='nav2_bt_navigator', executable='bt_navigator', name='bt_navigator',
             output='screen', parameters=[params, {'default_nav_to_pose_bt_xml': bt,
                                                  'default_nav_through_poses_bt_xml': str(root / 'config/navigate-through-regions.xml')}]),
        Node(package='nav2_lifecycle_manager', executable='lifecycle_manager',
             name='lifecycle_manager_navigation', output='screen', parameters=[{
                 'use_sim_time': False, 'autostart': False,
                 'node_names': ['controller_server', 'planner_server', 'behavior_server', 'bt_navigator',
                                'keepout_filter_mask_server', 'keepout_costmap_filter_info_server',
                                'speed_filter_mask_server', 'speed_costmap_filter_info_server']}]),
        Node(package='nav2_map_server', executable='map_server', name='keepout_filter_mask_server',
             output='screen', parameters=[{'use_sim_time': False, 'frame_id': 'map', 'topic_name': 'keepout_filter_mask',
                                           'yaml_filename': keepout_mask}]),
        Node(package='nav2_map_server', executable='costmap_filter_info_server', name='keepout_costmap_filter_info_server',
             output='screen', parameters=[{'use_sim_time': False, 'type': 0,
                                           'filter_info_topic': 'keepout_costmap_filter_info',
                                           # CostmapFilterInfo resolves relative mask names inside each
                                           # costmap namespace. Publish one shared mask at the ROS root.
                                           'mask_topic': '/keepout_filter_mask', 'base': 0.0, 'multiplier': 1.0}]),
        Node(package='nav2_map_server', executable='map_server', name='speed_filter_mask_server',
             output='screen', parameters=[{'use_sim_time': False, 'frame_id': 'map', 'topic_name': 'speed_filter_mask',
                                           'yaml_filename': speed_mask}]),
        Node(package='nav2_map_server', executable='costmap_filter_info_server', name='speed_costmap_filter_info_server',
             output='screen', parameters=[{'use_sim_time': False, 'type': 1,
                                           'filter_info_topic': 'speed_costmap_filter_info',
                                           'mask_topic': '/speed_filter_mask', 'base': 0.0, 'multiplier': 1.0}]),
        ExecuteProcess(cmd=['/usr/bin/python3', str(root / 'scripts/navigation/velocity_guard.py')],
                       output='screen'),
        ExecuteProcess(cmd=['/usr/bin/python3', str(root / 'scripts/navigation/scan_ready.py')],
                       output='screen'),
    ]
    handlers = [RegisterEventHandler(OnProcessExit(
        target_action=p, on_exit=[EmitEvent(event=Shutdown(reason='Navigation process exited'))],
    )) for p in processes]
    activate = ExecuteProcess(
        cmd=['/usr/bin/python3', str(root / 'scripts/navigation/activate.py')],
        output='screen')

    def activation_exited(event, context):
        if event.returncode != 0 and not context.is_shutdown:
            return [EmitEvent(event=Shutdown(reason='Navigation activation failed'))]
        return []

    handlers.append(RegisterEventHandler(OnProcessExit(
        target_action=activate, on_exit=activation_exited)))
    return LaunchDescription([
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('keepout_mask'), DeclareLaunchArgument('speed_mask'),
        *handlers, *processes, activate,
        Node(package='rviz2', executable='rviz2', name='navigation_rviz', output='screen',
             condition=IfCondition(LaunchConfiguration('rviz')),
             arguments=['-d', str(root / 'config/fishbot-navigation.rviz')]),
    ])

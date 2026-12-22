"""Launch Nav2 planning and dynamic avoidance for the warehouse course."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    bringup_share = get_package_share_directory('warehouse_robot_bringup')
    visualization_share = get_package_share_directory(
        'warehouse_robot_visualization'
    )
    mvp_parameters = os.path.join(bringup_share, 'config', 'mvp.yaml')
    nav2_parameters = os.path.join(bringup_share, 'config', 'nav2.yaml')
    default_map = os.path.join(
        bringup_share, 'maps', 'warehouse_v2', 'warehouse_v2.yaml'
    )
    rviz_config = os.path.join(
        visualization_share, 'rviz', 'warehouse_course.rviz'
    )

    dynamic_obstacle = LaunchConfiguration('dynamic_obstacle')
    scenario = LaunchConfiguration('scenario')
    transport_faults = LaunchConfiguration('transport_faults')
    require_hardware = LaunchConfiguration('require_hardware')
    map_file = LaunchConfiguration('map')
    localization_nodes = ['map_server', 'amcl']
    lifecycle_nodes = [
        'controller_server',
        'smoother_server',
        'planner_server',
        'behavior_server',
        'bt_navigator',
        'velocity_smoother',
        'collision_monitor',
    ]

    return LaunchDescription([
        DeclareLaunchArgument(
            'rviz', default_value='true', description='Start RViz2'
        ),
        DeclareLaunchArgument(
            'panel', default_value='true', description='Start operator panel'
        ),
        DeclareLaunchArgument(
            'dynamic_obstacle',
            default_value='true',
            description='Start dynamic actors in the selected scenario',
        ),
        DeclareLaunchArgument(
            'scenario',
            default_value='mixed_traffic',
            description='Warehouse V2 traffic scenario preset',
        ),
        DeclareLaunchArgument(
            'map',
            default_value=default_map,
            description='Versioned map YAML loaded by Nav2 map_server',
        ),
        DeclareLaunchArgument(
            'transport_faults',
            default_value='false',
            description='Proxy sensor topics through the 0.4 transport lab',
        ),
        DeclareLaunchArgument(
            'require_hardware',
            default_value='false',
            description='Require the 0.4 hardware profile before missions',
        ),
        DeclareLaunchArgument(
            'enable_training',
            default_value='true',
            description='Start course training controller node',
        ),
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
                        mvp_parameters,
                        {
                            'dynamic_obstacle_enabled': dynamic_obstacle,
                            'scenario_name': scenario,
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
                mvp_parameters,
                {
                    'dynamic_obstacle_enabled': dynamic_obstacle,
                    'scenario_name': scenario,
                    'map_topic': '/warehouse/map',
                },
            ],
            output='screen',
            condition=UnlessCondition(transport_faults),
        ),
        Node(
            package='warehouse_robot_safety',
            executable='safety_node',
            name='safety_supervisor',
            parameters=[
                mvp_parameters,
                {
                    'require_scan': True,
                    'require_odom': True,
                    'require_battery': True,
                    'require_localization': True,
                },
            ],
            output='screen',
        ),
        Node(
            package='warehouse_robot_visualization',
            executable='warehouse_visualizer',
            name='warehouse_visualizer',
            parameters=[
                {'scenario_name': scenario, 'publish_nav_map': False}
            ],
            output='screen',
        ),
        Node(
            package='nav2_map_server',
            executable='map_server',
            name='map_server',
            parameters=[nav2_parameters, {'yaml_filename': map_file}],
            output='screen',
        ),
        Node(
            package='nav2_amcl',
            executable='amcl',
            name='amcl',
            parameters=[nav2_parameters],
            output='screen',
        ),
        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_localization',
            parameters=[{
                'use_sim_time': False,
                'autostart': True,
                'node_names': localization_nodes,
                'bond_timeout': 4.0,
            }],
            output='screen',
        ),
        Node(
            package='warehouse_robot_localization',
            executable='localization_monitor',
            name='localization_monitor',
            parameters=[nav2_parameters],
            output='screen',
        ),
        Node(
            package='nav2_controller',
            executable='controller_server',
            name='controller_server',
            parameters=[nav2_parameters],
            remappings=[('cmd_vel', '/cmd_vel_nav_raw')],
            output='screen',
        ),
        Node(
            package='nav2_smoother',
            executable='smoother_server',
            name='smoother_server',
            parameters=[nav2_parameters],
            output='screen',
        ),
        Node(
            package='nav2_planner',
            executable='planner_server',
            name='planner_server',
            parameters=[nav2_parameters],
            output='screen',
        ),
        Node(
            package='nav2_behaviors',
            executable='behavior_server',
            name='behavior_server',
            parameters=[nav2_parameters],
            remappings=[('cmd_vel', '/cmd_vel_collision_in')],
            output='screen',
        ),
        Node(
            package='nav2_bt_navigator',
            executable='bt_navigator',
            name='bt_navigator',
            parameters=[nav2_parameters],
            output='screen',
        ),
        Node(
            package='nav2_velocity_smoother',
            executable='velocity_smoother',
            name='velocity_smoother',
            parameters=[nav2_parameters],
            remappings=[
                ('cmd_vel', '/cmd_vel_nav_raw'),
                ('cmd_vel_smoothed', '/cmd_vel_collision_in'),
            ],
            output='screen',
        ),
        Node(
            package='nav2_collision_monitor',
            executable='collision_monitor',
            name='collision_monitor',
            parameters=[nav2_parameters],
            output='screen',
        ),
        Node(
            package='warehouse_robot_bringup',
            executable='lifecycle_orchestrator',
            name='navigation_lifecycle_orchestrator',
            parameters=[{
                'node_names': lifecycle_nodes,
                'initial_delay_sec': 3.0,
                'node_timeout_sec': 45.0,
            }],
            output='screen',
        ),
        Node(
            package='warehouse_robot_mission',
            executable='nav2_mission_node',
            name='warehouse_mission',
            parameters=[
                nav2_parameters,
                {
                    'map_topic': '/warehouse/map',
                    'require_localization': True,
                    'require_hardware': require_hardware,
                },
            ],
            output='screen',
        ),
        Node(
            package='warehouse_robot_metrics',
            executable='metrics_node',
            name='warehouse_metrics',
            output='screen',
        ),
        Node(
            package='warehouse_robot_metrics',
            executable='training_node',
            name='warehouse_training',
            output='screen',
            condition=IfCondition(LaunchConfiguration('enable_training')),
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            name='warehouse_rviz',
            arguments=['-d', rviz_config],
            output='screen',
            condition=IfCondition(LaunchConfiguration('rviz')),
        ),
        Node(
            package='warehouse_robot_visualization',
            executable='operator_panel',
            name='warehouse_operator_panel',
            output='screen',
            condition=IfCondition(LaunchConfiguration('panel')),
        ),
    ])

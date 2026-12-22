from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription, RegisterEventHandler
from launch.conditions import IfCondition, UnlessCondition
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    description_dir = Path(get_package_share_directory("quadruped_description"))
    gazebo_dir = Path(get_package_share_directory("quadruped_gazebo"))
    bringup_dir = Path(get_package_share_directory("quadruped_bringup"))
    power_dir = Path(get_package_share_directory("quadruped_power"))
    gazebo_ros_dir = Path(get_package_share_directory("gazebo_ros"))
    model = str(description_dir / "urdf" / "quadruped.urdf.xacro")
    default_rviz_config = str(description_dir / "rviz" / "quadruped.rviz")
    controllers = str(gazebo_dir / "config" / "controllers.yaml")
    config = str(bringup_dir / "config" / "quadruped_0_8_0.yaml")
    default_endurance_profile = str(
        power_dir / "config" / "endurance" / "standard_walk.yaml"
    )
    world_name = LaunchConfiguration("world")
    gui = LaunchConfiguration("gui")
    paused = LaunchConfiguration("paused")
    rviz = LaunchConfiguration("rviz")
    rviz_config = LaunchConfiguration("rviz_config")
    spawn_x = LaunchConfiguration("spawn_x")
    spawn_y = LaunchConfiguration("spawn_y")
    spawn_z = LaunchConfiguration("spawn_z")
    spawn_yaw = LaunchConfiguration("spawn_yaw")
    gazebo_unstable_deg = LaunchConfiguration("gazebo_unstable_deg")
    endurance_profile = LaunchConfiguration("endurance_profile")
    world = PathJoinSubstitution([str(gazebo_dir), "worlds", world_name])

    robot_description = ParameterValue(
        Command([
            "xacro ", model,
            " sim_gazebo:=true",
            " controllers_file:=", controllers,
        ]),
        value_type=str,
    )
    gzserver = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(gazebo_ros_dir / "launch" / "gzserver.launch.py")),
        # Physics must stay paused while the model and effort controllers load;
        # otherwise the unpowered knees collapse before feedback is available.
        launch_arguments={"world": world, "pause": "true"}.items(),
    )
    gzclient = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(gazebo_ros_dir / "launch" / "gzclient.launch.py")),
        condition=IfCondition(gui),
    )
    state_publisher = Node(
        package="robot_state_publisher", executable="robot_state_publisher",
        name="quadruped_robot_state_publisher", output="screen",
        parameters=[{"robot_description": robot_description, "use_sim_time": True}],
    )
    visualization_bridge = Node(
        package="quadruped_gazebo", executable="gazebo_visualization_bridge.py",
        name="quadruped_gazebo_visualization_bridge", output="screen",
        parameters=[{
            "use_sim_time": True,
            "world_file": world,
            "world_frame": "world",
            "base_frame": "base_footprint",
        }],
    )
    rviz_node = Node(
        package="rviz2", executable="rviz2", name="quadruped_gazebo_rviz",
        arguments=["-d", rviz_config], condition=IfCondition(rviz), output="screen",
        parameters=[{"use_sim_time": True}],
    )
    spawn_robot = Node(
        package="gazebo_ros", executable="spawn_entity.py", output="screen",
        # Gazebo joint states start in STANDING_POSTURE; keep a small contact clearance.
        arguments=[
            "-entity", "fanmao_quadruped", "-topic", "robot_description",
            "-x", spawn_x, "-y", spawn_y, "-z", spawn_z, "-Y", spawn_yaw,
        ],
    )
    controllers_spawner = Node(
        package="controller_manager", executable="spawner", output="screen",
        arguments=[
            "joint_state_broadcaster", "quadruped_controller", "--inactive",
            "--controller-manager", "/controller_manager",
            "--controller-manager-timeout", "60",
        ],
    )
    start_controllers = RegisterEventHandler(
        OnProcessExit(target_action=spawn_robot, on_exit=[controllers_spawner])
    )
    unpause = ExecuteProcess(
        cmd=["ros2", "service", "call", "/unpause_physics", "std_srvs/srv/Empty", "{}"],
        output="screen",
        condition=UnlessCondition(paused),
    )
    activate_controllers = ExecuteProcess(
        cmd=[
            "ros2", "control", "switch_controllers", "--activate",
            "joint_state_broadcaster", "quadruped_controller",
            "--strict",
        ],
        output="screen",
        condition=UnlessCondition(paused),
    )
    start_control_after_load = RegisterEventHandler(
        OnProcessExit(
            target_action=controllers_spawner,
            # Start activation first; unpausing lets controller_manager finish
            # its switch while the versioned standing pose carries the model.
            on_exit=[activate_controllers, unpause],
        )
    )
    runtime_nodes = [
        Node(
            package="quadruped_state_estimation", executable="estimator_node",
            output="screen",
            parameters=[config, {
                "use_sim_time": True,
                "unstable_deg": ParameterValue(gazebo_unstable_deg, value_type=float),
            }],
        ),
        Node(package="quadruped_perception", executable="perception_node", output="screen", parameters=[config, {"use_sim_time": True}]),
        Node(
            package="quadruped_power", executable="power_node", output="screen",
            parameters=[config, endurance_profile, {"use_sim_time": True}],
        ),
        Node(
            package="quadruped_power", executable="energy_visualization", output="screen",
            parameters=[{"use_sim_time": True}],
        ),
        Node(package="quadruped_safety", executable="safety_node", output="screen", parameters=[config, {"use_sim_time": True}]),
        Node(package="quadruped_control", executable="control_node", output="screen", parameters=[config, {"use_sim_time": True, "initial_state": "STAND"}]),
        Node(package="quadruped_fault_injection", executable="fault_node", output="screen", parameters=[{"use_sim_time": True}]),
        Node(package="quadruped_gazebo", executable="gazebo_command_bridge.py", output="screen", parameters=[{"use_sim_time": True}]),
        Node(package="quadruped_gazebo", executable="gazebo_contact_bridge.py", output="screen", parameters=[{"use_sim_time": True}]),
    ]
    return LaunchDescription([
        DeclareLaunchArgument("gui", default_value="true"),
        DeclareLaunchArgument("paused", default_value="false"),
        DeclareLaunchArgument("rviz", default_value="true"),
        DeclareLaunchArgument("rviz_config", default_value=default_rviz_config),
        DeclareLaunchArgument("world", default_value="terrain_lab.world"),
        DeclareLaunchArgument("spawn_x", default_value="0.0"),
        DeclareLaunchArgument("spawn_y", default_value="0.0"),
        DeclareLaunchArgument("spawn_z", default_value="0.04"),
        DeclareLaunchArgument("spawn_yaw", default_value="0.0"),
        DeclareLaunchArgument("gazebo_unstable_deg", default_value="25.0"),
        DeclareLaunchArgument(
            "endurance_profile", default_value=default_endurance_profile
        ),
        gzserver, gzclient, state_publisher, visualization_bridge, rviz_node, spawn_robot,
        start_controllers, start_control_after_load, *runtime_nodes,
    ])

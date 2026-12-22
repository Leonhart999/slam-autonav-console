"""Start the Gazebo endurance laboratory with a versioned battery profile."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


PROFILES = {
    "standard_walk", "flat_trot", "standby", "high_load_trot",
    "slope_walk", "cold_battery", "aged_battery",
}


def _launch_gazebo(context):
    profile = LaunchConfiguration("profile").perform(context)
    if profile not in PROFILES:
        raise RuntimeError(
            f"unknown endurance profile {profile}; choose one of {sorted(PROFILES)}"
        )
    power = Path(get_package_share_directory("quadruped_power"))
    gazebo = Path(get_package_share_directory("quadruped_gazebo"))
    profile_file = str(power / "config" / "endurance" / f"{profile}.yaml")
    return [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(gazebo / "launch" / "quadruped_gazebo.launch.py")
            ),
            launch_arguments={
                "gui": LaunchConfiguration("gui"),
                "rviz": LaunchConfiguration("rviz"),
                "paused": LaunchConfiguration("paused"),
                "endurance_profile": profile_file,
            }.items(),
        )
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("profile", default_value="standard_walk"),
        DeclareLaunchArgument("gui", default_value="true"),
        DeclareLaunchArgument("rviz", default_value="true"),
        DeclareLaunchArgument("paused", default_value="false"),
        OpaqueFunction(function=_launch_gazebo),
    ])

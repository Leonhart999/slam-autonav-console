from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
JOINTS = [
    f"{leg}_{joint}"
    for leg in ("front_left", "front_right", "rear_left", "rear_right")
    for joint in ("hip_abduction", "hip_flexion", "knee")
]


def test_controller_owns_exactly_12_versioned_joints():
    config = yaml.safe_load((ROOT / "config" / "controllers.yaml").read_text(encoding="utf-8"))
    assert config["quadruped_controller"]["ros__parameters"]["joints"] == JOINTS
    manager = config["controller_manager"]["ros__parameters"]
    assert manager["quadruped_controller"]["type"] == "joint_trajectory_controller/JointTrajectoryController"


def test_world_contains_required_terrain_and_deterministic_physics():
    text = (ROOT / "worlds" / "terrain_lab.world").read_text(encoding="utf-8")
    for model in ("hard_flat", "low_friction_lane", "soft_ground_patch", "slope_15deg", "standard_stairs"):
        assert f'name="{model}"' in text
    assert "<max_step_size>0.001</max_step_size>" in text
    assert "<real_time_update_rate>1000</real_time_update_rate>" in text
    assert "<mu>0.18</mu>" in text
    assert "0.261799" in text
    assert "<uri>model://" not in text
    assert 'filename="libgazebo_ros_state.so"' in text
    assert "<namespace>/gazebo</namespace>" in text


def test_launch_uses_gazebo_ros2_control_and_runtime_bridges():
    launch = (ROOT / "launch" / "quadruped_gazebo.launch.py").read_text(encoding="utf-8")
    assert "sim_gazebo:=true" in launch
    assert "gazebo_command_bridge.py" in launch
    assert "gazebo_contact_bridge.py" in launch
    assert "gazebo_visualization_bridge.py" in launch
    assert 'DeclareLaunchArgument("rviz", default_value="true")' in launch
    assert 'package="rviz2"' in launch
    assert "quadruped_controller" in launch
    assert '"--inactive"' in launch
    assert '"/unpause_physics"' in launch
    assert "start_control_after_load" in launch
    assert 'on_exit=[activate_controllers, unpause]' in launch
    assert '"initial_state": "STAND"' in launch
    assert 'DeclareLaunchArgument("spawn_z", default_value="0.04")' in launch
    assert "quadruped_perception" in launch
    assert "quadruped_0_8_0.yaml" in launch
    assert 'package="quadruped_power"' in launch
    assert 'executable="energy_visualization"' in launch
    assert 'DeclareLaunchArgument(' in launch and '"endurance_profile"' in launch
    for argument in ("spawn_x", "spawn_y", "spawn_z", "spawn_yaw"):
        assert f'DeclareLaunchArgument("{argument}"' in launch
    assert 'DeclareLaunchArgument("gazebo_unstable_deg", default_value="25.0")' in launch
    assert '"unstable_deg": ParameterValue(gazebo_unstable_deg, value_type=float)' in launch


def test_controller_uses_effort_feedback_instead_of_joint_teleportation():
    config = yaml.safe_load((ROOT / "config" / "controllers.yaml").read_text(encoding="utf-8"))
    controller = config["quadruped_controller"]["ros__parameters"]
    assert controller["command_interfaces"] == ["effort"]
    assert set(controller["gains"]) == set(JOINTS)


def test_ros_executables_are_forced_to_lf_for_wsl_checkouts():
    attributes = (WORKSPACE / ".gitattributes").read_text(encoding="utf-8")
    assert "/src/quadruped_gazebo/scripts/*.py text eol=lf" in attributes
    assert "/scripts/*.sh text eol=lf" in attributes
    for script in (ROOT / "scripts").glob("*.py"):
        assert b"\r\n" not in script.read_bytes()


def test_terrain_teleporter_pauses_physics_around_pose_change():
    text = (ROOT / "scripts" / "terrain_teleport.py").read_text(encoding="utf-8")
    assert '"/gazebo/set_entity_state"' in text
    assert '"/pause_physics"' in text
    assert '"/unpause_physics"' in text
    assert text.index('"/pause_physics"') < text.index('"/unpause_physics"')

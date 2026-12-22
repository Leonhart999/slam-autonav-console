from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_unified_launch_contains_complete_0_8_0_stack():
    text = (ROOT / "launch" / "quadruped.launch.py").read_text(encoding="utf-8")
    for package in (
        "quadruped_simulation", "quadruped_state_estimation", "quadruped_safety",
        "quadruped_control", "quadruped_fault_injection", "quadruped_description",
        "quadruped_perception", "quadruped_actuator", "diagnostics_node",
        "quadruped_power", "quadruped_communication",
        "quadruped_hmi", "quadruped_reliability", "quadruped_sensor_health",
    ):
        assert package in text


def test_thresholds_are_versioned_in_config():
    text = (ROOT / "config" / "quadruped_0_8_0.yaml").read_text(encoding="utf-8")
    assert "warning_deg: 8.0" in text
    assert "unstable_deg: 15.0" in text
    assert "fallen_deg: 35.0" in text
    assert "motion_command_timeout: 0.30" in text
    assert "contact_timeout: 0.12" in text
    assert "freshness_timeout_seconds: 0.30" in text
    assert "terrain_profile: flat" in text
    assert "quadruped_control_diagnostics:" in text
    assert "quadruped_actuator:" in text
    assert "quadruped_power:" in text
    assert "quadruped_communication:" in text
    assert "quadruped_hmi:" in text
    assert "quadruped_reliability:" in text
    assert "quadruped_sensor_health:" in text
    assert "dynamic_mode: false" in text


def test_sil_world_frame_is_connected_to_odom_for_rviz():
    text = (ROOT / "launch" / "quadruped.launch.py").read_text(encoding="utf-8")
    assert 'package="tf2_ros"' in text
    assert 'executable="static_transform_publisher"' in text
    assert '"--frame-id", "world"' in text
    assert '"--child-frame-id", "odom"' in text

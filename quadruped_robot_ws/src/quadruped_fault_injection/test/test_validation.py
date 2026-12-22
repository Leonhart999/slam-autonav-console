from quadruped_fault_injection.validation import validate_fault


def test_supported_faults_are_accepted():
    assert validate_fault("imu_roll_deg", 18.0, 2.0)[0]
    assert validate_fault("mpc_infeasible", 1.0, 1.0)[0]
    assert validate_fault("actuator_overcurrent", 35.0, 1.0)[0]
    assert validate_fault("joint_bus_disconnect", 1.0, 1.0)[0]
    assert validate_fault("battery_undervoltage", 36.0, 1.0)[0]
    assert validate_fault("can_bus_off", 1.0, 1.0)[0]
    assert validate_fault("command_link_loss", 1.0, 1.0)[0]
    assert validate_fault("main_process_crash", 1.0, 1.0)[0]
    assert validate_fault("storage_full", 1.0, 1.0)[0]
    assert validate_fault("all_contact_loss", 0.0, 1.0)[0]
    assert validate_fault("none", 0.0, 0.0)[0]


def test_unknown_nonfinite_and_unbounded_faults_are_rejected():
    assert not validate_fault("magic", 0.0, 1.0)[0]
    assert not validate_fault("imu_roll_deg", float("nan"), 1.0)[0]
    assert not validate_fault("imu_roll_deg", 100.0, 1.0)[0]
    assert not validate_fault("imu_dropout", 0.0, 31.0)[0]
    assert not validate_fault("battery_low_soc", 101.0, 1.0)[0]


def test_perception_faults_are_bounded():
    assert validate_fault("perception_dropout", 0.0, 0.5)[0]
    assert validate_fault("map_freeze", 0.0, 0.5)[0]
    assert validate_fault("camera_occlusion", 0.5, 0.5)[0]
    assert not validate_fault("camera_occlusion", 1.1, 0.5)[0]


def test_0_7_2_sensor_and_estimator_faults_are_bounded():
    for fault_type, value in (
        ("imu_freeze", 0.0), ("imu_outlier", 1.0),
        ("imu_high_noise", 0.8), ("encoder_stuck", 1.0),
        ("contact_false_positive", 1.0),
        ("contact_false_negative", 1.0), ("estimator_nan", 0.0),
        ("estimator_jump", 1.0), ("estimator_delay", 120.0),
    ):
        assert validate_fault(fault_type, value, 1.0)[0]
    assert not validate_fault("contact_false_positive", 1.1, 1.0)[0]
    assert not validate_fault("estimator_delay", 501.0, 1.0)[0]
    assert not validate_fault("estimator_jump", 11.0, 1.0)[0]

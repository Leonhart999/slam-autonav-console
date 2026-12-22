"""Fault request validation independent of ROS."""

import math


ALLOWED_FAULTS = {
    "none", "imu_roll_deg", "imu_pitch_deg", "imu_dropout",
    "front_left_contact_loss", "front_right_contact_loss",
    "rear_left_contact_loss", "rear_right_contact_loss",
    "all_contact_loss", "joint_command_freeze",
    "perception_dropout", "map_freeze", "camera_occlusion",
    "mpc_infeasible", "control_overrun", "torque_limit_bypass",
    "actuator_overcurrent", "actuator_overtemperature", "feedback_dropout",
    "joint_bus_disconnect", "joint_stall",
    "battery_undervoltage", "battery_overcurrent",
    "battery_overtemperature", "battery_low_soc",
    "can_bus_off", "can_error_burst", "command_link_loss", "rc_link_loss",
    "malformed_command", "time_sync_drift", "control_watchdog_timeout",
    "main_process_crash", "storage_full", "resource_leak",
    "watchdog_false_trigger", "api_overload", "regression_degradation",
    "imu_freeze", "imu_outlier", "imu_high_noise", "encoder_stuck",
    "contact_false_positive", "contact_false_negative", "estimator_nan",
    "estimator_jump", "estimator_delay",
}


def validate_fault(fault_type, value, duration):
    if fault_type not in ALLOWED_FAULTS:
        return False, f"unsupported fault_type {fault_type}"
    if not math.isfinite(value) or not math.isfinite(duration):
        return False, "fault value and duration must be finite"
    if fault_type == "none":
        return (duration == 0.0, "clear fault" if duration == 0.0 else "none requires zero duration")
    if not 0.05 <= duration <= 30.0:
        return False, "duration must be between 0.05 and 30 seconds"
    if fault_type in {"imu_roll_deg", "imu_pitch_deg"} and abs(value) > 90.0:
        return False, "IMU angle fault must be within +/-90 degrees"
    if fault_type == "camera_occlusion" and not 0.0 <= value <= 1.0:
        return False, "camera occlusion must be between 0 and 1"
    if fault_type == "feedback_dropout" and not 0.0 <= value <= 1.0:
        return False, "feedback dropout must be between 0 and 1"
    if fault_type == "battery_low_soc" and not 0.0 <= value <= 100.0:
        return False, "battery SOC must be between 0 and 100"
    if fault_type in {"contact_false_positive", "contact_false_negative"}:
        if not 0.0 <= value <= 1.0:
            return False, "contact fault ratio must be between 0 and 1"
    if fault_type == "estimator_delay" and not 0.0 <= value <= 500.0:
        return False, "estimator delay must be between 0 and 500 ms"
    if fault_type == "estimator_jump" and abs(value) > 10.0:
        return False, "estimator jump must be within +/-10 m"
    return True, "fault request valid"

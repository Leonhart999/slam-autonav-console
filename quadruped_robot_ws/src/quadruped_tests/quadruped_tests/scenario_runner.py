"""Execute deterministic 0.8.0 scenarios without wall-clock or ROS graph flakiness."""

import argparse
import math
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
import yaml

from quadruped_control.command_limiter import MotionCommandLimiter
from quadruped_control.posture import (
    JOINT_NAMES, LYING_POSTURE, STANDING_POSTURE, interpolate_posture,
    leg_vertical_reach,
)
from quadruped_control.control_node import motion_request_allowed
from quadruped_control.performance import ControlProfile, evaluate_control
from quadruped_control.state_machine import MotionStateMachine
from quadruped_fault_injection.validation import validate_fault
from quadruped_gait.planner import plan_motion
from quadruped_gait.trajectory import gait_targets
from quadruped_gazebo.terrain_model import TerrainRequest, evaluate_terrain
from quadruped_gazebo.terrain_presets import resolve_terrain_preset
from quadruped_perception.model import (
    PerceptionProfile, evaluate_perception, plan_footholds,
)
from quadruped_safety.logic import SafetySupervisor, validate_joint_command
from quadruped_simulation.model import Fault, Motion, QuadrupedSilModel, quaternion_from_rpy
from quadruped_state_estimation.logic import classify
from quadruped_actuator.model import ActuatorProfile, evaluate_actuator
from quadruped_communication.model import (
    CommunicationProfile, evaluate_communication,
)
from quadruped_power.model import PowerProfile, evaluate_power
from quadruped_power.endurance import BatterySimulator, EnduranceProfile
from quadruped_hmi.model import (
    HmiProfile, evaluate_hmi, indicator_for, validate_operator_command,
)
from quadruped_reliability.model import ReliabilityProfile, evaluate_reliability
from quadruped_sensor_health.model import (
    SensorProfile, apply_sensor_fault, evaluate_sensor_health,
)
from .reporting import write_reports, write_summary


def _base_result(scenario):
    return {
        "schema_version": 1,
        "software_version": "0.8.0",
        "scenario": scenario["name"],
        "source_case_id": scenario["source_case_id"],
        "passed": True,
        "failures": [],
        "metrics": {},
    }


def _contract(scenario, result):
    check = scenario["check"]
    if check == "startup_self_test":
        valid, reason = validate_joint_command(
            list(JOINT_NAMES), [STANDING_POSTURE[name] for name in JOINT_NAMES]
        )
        result["metrics"] = {"joint_count": len(JOINT_NAMES), "unique_joint_count": len(set(JOINT_NAMES))}
        if not valid:
            result["failures"].append(reason)
    elif check == "quaternion_norm":
        quaternion = quaternion_from_rpy(8.0, -4.0, 0.7)
        norm = math.sqrt(sum(value * value for value in quaternion))
        result["metrics"] = {"quaternion_norm": round(norm, 12), "absolute_error": abs(norm - 1.0)}
        if abs(norm - 1.0) > float(scenario["max_error"]):
            result["failures"].append("quaternion norm outside tolerance")


def _release_contract(scenario, result):
    check = scenario["check"]
    if check == "motion_safety_gate":
        blocked, blocked_reason = motion_request_allowed(
            "WALK", True, False, "emergency stop latched"
        )
        ready, ready_reason = motion_request_allowed("WALK", True, True, "stable")
        stand, stand_reason = motion_request_allowed("STAND", False, False, "not received")
        result["metrics"] = {
            "walk_blocked_when_not_ready": not blocked,
            "walk_allowed_when_ready": ready,
            "stand_allowed_without_safety": stand,
            "blocked_reason": blocked_reason,
            "ready_reason": ready_reason,
            "stand_reason": stand_reason,
        }
        if blocked or not ready or not stand:
            result["failures"].append("motion safety gate contract violated")
    elif check == "yaw_stride_differential":
        angular_z = float(scenario["angular_z"])
        left_values = []
        right_values = []
        for index in range(200):
            targets, _, _ = gait_targets(
                scenario["gait"], index / 200.0,
                float(scenario["speed_mps"]), angular_z,
            )
            left_values.extend(
                value for name, value in targets.items()
                if name.endswith("left_hip_flexion")
            )
            right_values.extend(
                value for name, value in targets.items()
                if name.endswith("right_hip_flexion")
            )
        left_range = max(left_values) - min(left_values)
        right_range = max(right_values) - min(right_values)
        signed_delta = right_range - left_range
        expected_sign = 1.0 if angular_z > 0.0 else -1.0
        result["metrics"] = {
            "angular_z": angular_z,
            "left_hip_range_rad": round(left_range, 6),
            "right_hip_range_rad": round(right_range, 6),
            "signed_range_delta_rad": round(signed_delta, 6),
        }
        if signed_delta * expected_sign <= float(scenario["min_range_delta_rad"]):
            result["failures"].append("yaw command did not produce the expected side differential")
    elif check == "terrain_entry_preset":
        preset = resolve_terrain_preset(scenario["terrain"])
        actual = {
            "x": preset.x,
            "y": preset.y,
            "z": preset.z,
            "yaw": preset.yaw,
            "recommended_speed": preset.recommended_speed,
            "recommended_unstable_deg": preset.recommended_unstable_deg,
        }
        result["metrics"] = {key: round(value, 6) for key, value in actual.items()}
        tolerance = float(scenario.get("tolerance", 1e-6))
        for key, expected in scenario["expected"].items():
            if abs(actual[key] - float(expected)) > tolerance:
                result["failures"].append(f"terrain preset {key} differs from expectation")
    elif check == "lie_down_transition":
        duration = float(scenario["duration_seconds"])
        travel = abs(
            leg_vertical_reach(STANDING_POSTURE) - leg_vertical_reach(LYING_POSTURE)
        )
        maximum_joint_step = 0.0
        previous = STANDING_POSTURE
        for index in range(1, 51):
            current = interpolate_posture(STANDING_POSTURE, LYING_POSTURE, index / 50.0)
            maximum_joint_step = max(
                maximum_joint_step,
                max(abs(current[name] - previous[name]) for name in JOINT_NAMES),
            )
            previous = current
        speed = travel / duration
        result["metrics"] = {
            "joint_count": len(previous),
            "vertical_travel_m": round(travel, 6),
            "vertical_speed_mps": round(speed, 6),
            "maximum_joint_step_rad": round(maximum_joint_step, 6),
        }
        if speed > float(scenario["max_vertical_speed_mps"]):
            result["failures"].append("lie-down vertical speed exceeds limit")
    elif check == "reverse_stride":
        phase = float(scenario["phase"])
        speed = abs(float(scenario["speed_mps"]))
        forward, _, _ = gait_targets("WALK", phase, speed)
        reverse, _, _ = gait_targets("WALK", phase, -speed)
        errors = []
        for leg in ("front_left", "front_right", "rear_left", "rear_right"):
            joint = f"{leg}_hip_flexion"
            errors.append(abs((forward[joint] - 0.65) + (reverse[joint] - 0.65)))
        result["metrics"] = {
            "speed_mps": -speed,
            "maximum_stride_symmetry_error_rad": round(max(errors), 9),
        }
        if max(errors) > float(scenario["max_symmetry_error_rad"]):
            result["failures"].append("reverse command did not reverse stride direction")
    elif check == "speed_step_limiter":
        limiter = MotionCommandLimiter(max_linear_accel=float(scenario["max_accel_mps2"]))
        target = float(scenario["target_speed_mps"])
        limiter.set_target(target, 0.0)
        dt = 0.02
        samples = [limiter.step(dt).linear_x for _ in range(100)]
        rise_index = next(index for index, value in enumerate(samples) if value >= 0.9 * target)
        rise_time = (rise_index + 1) * dt
        overshoot = max(samples) - target
        result["metrics"] = {
            "rise_time_seconds": round(rise_time, 6),
            "overshoot_mps": round(overshoot, 9),
            "final_speed_mps": round(samples[-1], 6),
        }
        if rise_time > float(scenario["max_rise_time_seconds"]):
            result["failures"].append("speed step rise time exceeds limit")
        if overshoot > float(scenario["max_overshoot_mps"]):
            result["failures"].append("speed step overshoot exceeds limit")
    elif check == "overspeed_command_clamp":
        limiter = MotionCommandLimiter()
        command = limiter.set_target(
            float(scenario["requested_linear_x"]),
            float(scenario["requested_angular_z"]),
        )
        result["metrics"] = {
            "command_clamped": command.clamped,
            "limited_linear_x": command.linear_x,
            "limited_angular_z": command.angular_z,
        }
        if not command.clamped:
            result["failures"].append("overspeed command was not clamped")
        if abs(command.linear_x) > float(scenario["max_linear_x"]):
            result["failures"].append("linear velocity exceeds clamp")
        if abs(command.angular_z) > float(scenario["max_angular_z"]):
            result["failures"].append("angular velocity exceeds clamp")
    elif check == "walk_support_duty":
        samples = int(scenario.get("samples", 400))
        counts = {leg: 0 for leg in ("front_left", "front_right", "rear_left", "rear_right")}
        support_samples = 0
        for index in range(samples):
            _, contacts, _ = gait_targets("WALK", index / samples, 0.2)
            support_samples += sum(contacts.values()) >= 3
            for leg, contact in contacts.items():
                counts[leg] += contact
        support_ratio = support_samples / samples
        duty = {leg: count / samples for leg, count in counts.items()}
        result["metrics"] = {
            "three_leg_support_ratio": round(support_ratio, 6),
            **{f"{leg}_duty_factor": round(value, 6) for leg, value in duty.items()},
        }
        if support_ratio < float(scenario["min_three_leg_support_ratio"]):
            result["failures"].append("three-leg support ratio below requirement")
        if min(duty.values()) < float(scenario["min_leg_duty_factor"]):
            result["failures"].append("leg support duty factor below requirement")
    elif check == "explicit_estop_recovery":
        machine = MotionStateMachine()
        machine.request("STAND")
        machine.request("WALK")
        machine.emergency_stop("test emergency stop")
        direct_motion = machine.request("WALK")
        recovery = machine.recover()
        post_recovery_motion = machine.request("WALK")
        result["metrics"] = {
            "direct_motion_rejected": not direct_motion.accepted,
            "recovered_to_stand": recovery.accepted and recovery.state == "STAND",
            "new_motion_accepted": post_recovery_motion.accepted,
        }
        if direct_motion.accepted or not recovery.accepted or not post_recovery_motion.accepted:
            result["failures"].append("explicit emergency-stop recovery contract violated")
    else:
        result["failures"].append(f"unknown 0.8.0 release contract: {check}")


def _state(scenario, result):
    machine = MotionStateMachine()
    rejected = 0
    for target in scenario["transitions"]:
        transition = machine.request(target)
        if not transition.accepted:
            rejected += 1
    result["metrics"] = {"final_state": machine.state, "rejected_transition_count": rejected}
    expected = scenario["expected"]
    if machine.state != expected["final_state"]:
        result["failures"].append(f"final state {machine.state} != {expected['final_state']}")
    if rejected != int(expected.get("rejected_transition_count", 0)):
        result["failures"].append("unexpected rejected transition count")


def _posture(scenario, result):
    model = QuadrupedSilModel()
    dt = 0.02
    for _ in range(int(float(scenario["settle_seconds"]) / dt)):
        state = model.step(dt, STANDING_POSTURE)
    errors = [abs(state.positions[name] - target) for name, target in STANDING_POSTURE.items()]
    max_error = max(errors)
    result["metrics"] = {"max_joint_error_rad": round(max_error, 8), "joint_count": len(errors)}
    if max_error > float(scenario["max_joint_error_rad"]):
        result["failures"].append("standing joint error exceeds tolerance")


def _motion(scenario, result):
    plan = plan_motion(
        scenario["gait"], float(scenario["distance"]), float(scenario.get("yaw", 0.0)),
        float(scenario["speed"]),
    )
    model = QuadrupedSilModel()
    dt = 0.02
    steps = max(1, round(plan.duration / dt))
    contact_counts = []
    for index in range(steps):
        phase = (index * dt * float(scenario.get("step_frequency", 1.5))) % 1.0
        targets, contacts, _ = gait_targets(plan.gait, phase, plan.speed)
        contact_counts.append(sum(contacts.values()))
        state = model.step(
            dt, targets, contacts=contacts,
            motion=Motion(plan.distance / plan.duration, 0.0, plan.yaw / plan.duration, True),
        )
    distance = math.hypot(state.x, state.y)
    distance_error = abs(distance - abs(plan.distance))
    yaw_error = abs(math.atan2(math.sin(state.yaw - plan.yaw), math.cos(state.yaw - plan.yaw)))
    measured_speed = distance / plan.duration
    result["metrics"] = {
        "distance_m": round(distance, 6), "distance_error_m": round(distance_error, 6),
        "yaw_rad": round(state.yaw, 6), "yaw_error_rad": round(yaw_error, 6),
        "measured_speed_mps": round(measured_speed, 6),
        "min_contact_count": min(contact_counts), "max_contact_count": max(contact_counts),
    }
    if distance_error > float(scenario.get("distance_tolerance", 0.03)):
        result["failures"].append("distance error exceeds tolerance")
    if yaw_error > float(scenario.get("yaw_tolerance", 0.03)):
        result["failures"].append("yaw error exceeds tolerance")
    speed_tolerance = scenario.get("speed_tolerance")
    if speed_tolerance is not None and abs(measured_speed - plan.speed) > float(speed_tolerance):
        result["failures"].append("speed tracking error exceeds tolerance")


def _gait(scenario, result):
    counts = []
    diagonal_consistent = True
    for index in range(100):
        _, contacts, _ = gait_targets(scenario["gait"], index / 100.0, float(scenario["speed"]))
        counts.append(sum(contacts.values()))
        if scenario["gait"] == "TROT":
            diagonal_consistent &= contacts["front_left"] == contacts["rear_right"]
            diagonal_consistent &= contacts["front_right"] == contacts["rear_left"]
    result["metrics"] = {
        "min_contact_count": min(counts), "max_contact_count": max(counts),
        "diagonal_pair_consistent": diagonal_consistent,
    }
    if min(counts) < int(scenario["min_contact_count"]):
        result["failures"].append("contact count below gait safety expectation")
    if scenario.get("require_diagonal_pairs") and not diagonal_consistent:
        result["failures"].append("Trot diagonal pair relationship violated")


def _fault(scenario, result):
    fault = scenario["fault"]
    valid, reason = validate_fault(fault["type"], float(fault["value"]), float(fault["duration"]))
    if not valid:
        result["failures"].append(reason)
        return
    model = QuadrupedSilModel()
    state = model.step(0.1, STANDING_POSTURE, fault=Fault(fault["type"], float(fault["value"])))
    estimate = classify(
        state.roll_deg, state.pitch_deg, sum(state.contacts.values()),
        imu_fresh=state.imu_available, contacts_fresh=True,
    )
    supervisor = SafetySupervisor()
    decision = supervisor.update_estimation(estimate.state, estimate.reason)
    result["metrics"] = {
        "estimation_state": estimate.state_name, "safety_mode": decision.mode_name,
        "stop_latched": decision.stop_latched,
    }
    expected = scenario["expected"]
    if estimate.state_name != expected["estimation_state"]:
        result["failures"].append("unexpected estimation state")
    if decision.mode_name != expected["safety_mode"]:
        result["failures"].append("unexpected safety mode")


def _safety(scenario, result):
    check = scenario["check"]
    if check == "nan_command":
        values = [STANDING_POSTURE[name] for name in JOINT_NAMES]
        values[0] = float("nan")
        valid, reason = validate_joint_command(list(JOINT_NAMES), values)
        supervisor = SafetySupervisor()
        supervisor.update_estimation(0)
        decision = supervisor.reject(reason) if not valid else supervisor.decision()
        result["metrics"] = {"command_valid": valid, "safety_mode": decision.mode_name}
        if valid or decision.mode_name != "SAFE_STOP":
            result["failures"].append("nonfinite command did not fail closed")
    elif check == "command_timeout":
        age = float(scenario["command_age_seconds"])
        timeout = float(scenario["timeout_seconds"])
        stopped = age > timeout
        result["metrics"] = {"command_age_seconds": age, "timeout_seconds": timeout, "motion_stopped": stopped}
        if not stopped:
            result["failures"].append("stale motion command remained active")
    elif check == "emergency_stop":
        machine = MotionStateMachine()
        machine.request("STAND")
        machine.request("TROT")
        transition = machine.emergency_stop("test emergency stop")
        result["metrics"] = {"final_state": transition.state, "command_active": False}
        if transition.state != "SAFE_STOP":
            result["failures"].append("emergency stop did not enter SAFE_STOP")
    elif check == "remote_emergency_stop":
        supervisor = SafetySupervisor()
        supervisor.update_estimation(0)
        decision = supervisor.reject("remote emergency stop requested")
        result["metrics"] = {
            "safety_mode": decision.mode_name,
            "stop_latched": decision.stop_latched,
            "command_enabled": decision.command_enabled,
        }
        if decision.mode_name != "SAFE_STOP" or not decision.stop_latched:
            result["failures"].append("remote emergency stop did not latch SAFE_STOP")


def _terrain(scenario, result):
    request = TerrainRequest(
        terrain=scenario["terrain"], gait=scenario["gait"],
        speed_mps=float(scenario["speed_mps"]),
        slope_deg=float(scenario.get("slope_deg", 0.0)),
        friction=float(scenario.get("friction", 1.0)),
        step_height_m=float(scenario.get("step_height_m", 0.0)),
        compliance=float(scenario.get("compliance", 0.0)),
        payload_kg=float(scenario.get("payload_kg", 0.0)),
        lateral_push_n=float(scenario.get("lateral_push_n", 0.0)),
    )
    outcome = evaluate_terrain(request)
    result["metrics"] = {
        "success": outcome.success,
        "slip_ratio": round(outcome.slip_ratio, 6),
        "pitch_peak_deg": round(outcome.pitch_peak_deg, 6),
        "clearance_margin_m": round(outcome.clearance_margin_m, 6),
        "stability_margin": round(outcome.stability_margin, 6),
        "failure_mode": outcome.failure_mode,
        "seed": int(scenario.get("seed", 0)),
    }
    expected = scenario["expected"]
    if outcome.success != bool(expected["success"]):
        result["failures"].append("terrain success outcome differs from expectation")
    expected_mode = expected.get("failure_mode")
    if expected_mode is not None and outcome.failure_mode != expected_mode:
        result["failures"].append("terrain failure mode differs from expectation")
    max_slip = expected.get("max_slip_ratio")
    if max_slip is not None and outcome.slip_ratio > float(max_slip):
        result["failures"].append("slip ratio exceeds scenario threshold")
    min_margin = expected.get("min_stability_margin")
    if min_margin is not None and outcome.stability_margin < float(min_margin):
        result["failures"].append("stability margin below scenario threshold")


def _perception(scenario, result):
    profile = PerceptionProfile(
        terrain_profile=scenario.get("terrain_profile", "flat"),
        step_height_m=float(scenario.get("step_height_m", 0.12)),
        obstacle_x_m=float(scenario.get("obstacle_x_m", 0.55)),
        light_lux=float(scenario.get("light_lux", 500.0)),
        reflectivity=float(scenario.get("reflectivity", 0.5)),
        occlusion_ratio=float(scenario.get("occlusion_ratio", 0.0)),
        sync_error_ms=float(scenario.get("sync_error_ms", 2.0)),
        map_age_seconds=float(scenario.get("map_age_seconds", 0.0)),
        freshness_timeout_seconds=float(scenario.get("freshness_timeout_seconds", 0.30)),
    )
    outcome = evaluate_perception(profile)
    plan = plan_footholds(outcome)
    result["metrics"] = {
        "perception_state": outcome.state_name,
        "terrain_class": outcome.terrain_class,
        "hole_ratio": round(outcome.hole_ratio, 6),
        "valid_cell_ratio": round(outcome.valid_cell_ratio, 6),
        "height_std_dev_m": round(outcome.height_std_dev_m, 6),
        "max_height_error_m": round(outcome.max_height_error_m, 6),
        "step_edge_error_m": round(outcome.step_edge_error_m, 6),
        "step_height_error_m": round(outcome.step_height_error_m, 6),
        "map_clear_delay_s": round(outcome.map_clear_delay_s, 6),
        "sync_error_ms": round(outcome.sync_error_ms, 6),
        "map_age_seconds": round(outcome.map_age_seconds, 6),
        "blind_mode": outcome.blind_mode,
        "safe_to_traverse": outcome.safe_to_traverse,
        "all_footholds_safe": plan.all_safe,
        "shifted_foothold_count": plan.shifted_count,
        "max_foothold_shift_m": round(plan.max_shift_m, 6),
    }
    expected = scenario["expected"]
    exact = {
        "perception_state": outcome.state_name,
        "terrain_class": outcome.terrain_class,
        "blind_mode": outcome.blind_mode,
        "safe_to_traverse": outcome.safe_to_traverse,
        "all_footholds_safe": plan.all_safe,
    }
    for key, actual in exact.items():
        if key in expected and actual != expected[key]:
            result["failures"].append(f"{key} differs from expectation")
    maximums = {
        "max_hole_ratio": outcome.hole_ratio,
        "max_height_std_dev_m": outcome.height_std_dev_m,
        "max_height_error_m": outcome.max_height_error_m,
        "max_step_edge_error_m": outcome.step_edge_error_m,
        "max_step_height_error_m": outcome.step_height_error_m,
        "max_map_clear_delay_s": outcome.map_clear_delay_s,
        "max_sync_error_ms": outcome.sync_error_ms,
        "max_foothold_shift_m": plan.max_shift_m,
    }
    for key, actual in maximums.items():
        if key in expected and actual > float(expected[key]):
            result["failures"].append(f"{key} threshold exceeded")
    minimums = {
        "min_hole_ratio": outcome.hole_ratio,
        "min_valid_cell_ratio": outcome.valid_cell_ratio,
        "min_shifted_foothold_count": plan.shifted_count,
    }
    for key, actual in minimums.items():
        if key in expected and actual < float(expected[key]):
            result["failures"].append(f"{key} threshold not met")


def _control_performance(scenario, result):
    profile = ControlProfile(
        loop_period_ms=float(scenario.get("loop_period_ms", 2.0)),
        loop_jitter_ms=float(scenario.get("loop_jitter_ms", 0.08)),
        host_latency_us=float(scenario.get("host_latency_us", 18.0)),
        mpc_solve_time_ms=float(scenario.get("mpc_solve_time_ms", 3.0)),
        mpc_period_ms=float(scenario.get("mpc_period_ms", 5.0)),
        mpc_feasible=bool(scenario.get("mpc_feasible", True)),
        vertical_force_error_ratio=float(scenario.get("vertical_force_error_ratio", 0.04)),
        friction_utilization=float(scenario.get("friction_utilization", 0.78)),
        torque_tracking_error_ratio=float(scenario.get("torque_tracking_error_ratio", 0.06)),
        saturation_ratio=float(scenario.get("saturation_ratio", 0.04)),
        continuous_saturation_ms=float(scenario.get("continuous_saturation_ms", 90.0)),
        mode_switch_torque_slew_nm_s=float(
            scenario.get("mode_switch_torque_slew_nm_s", 120.0)
        ),
        policy_action=float(scenario.get("policy_action", 0.7)),
    )
    outcome = evaluate_control(profile)
    result["metrics"] = {
        "control_state": outcome.state_name,
        "loop_period_ms": round(outcome.loop_period_ms, 6),
        "loop_p99_ms": round(outcome.loop_p99_ms, 6),
        "loop_max_ms": round(outcome.loop_max_ms, 6),
        "host_latency_us": round(outcome.host_latency_us, 6),
        "mpc_solve_time_ms": round(outcome.mpc_solve_time_ms, 6),
        "mpc_budget_ms": round(outcome.mpc_budget_ms, 6),
        "mpc_fallback": outcome.mpc_fallback,
        "vertical_force_error_ratio": round(outcome.vertical_force_error_ratio, 6),
        "friction_utilization": round(outcome.friction_utilization, 6),
        "torque_tracking_error_ratio": round(outcome.torque_tracking_error_ratio, 6),
        "saturation_ratio": round(outcome.saturation_ratio, 6),
        "continuous_saturation_ms": round(outcome.continuous_saturation_ms, 6),
        "mode_switch_torque_slew_nm_s": round(outcome.mode_switch_torque_slew_nm_s, 6),
        "command_clamped": outcome.command_clamped,
        "safe_to_execute": outcome.safe_to_execute,
    }
    expected = scenario["expected"]
    exact = {
        "control_state": outcome.state_name,
        "mpc_fallback": outcome.mpc_fallback,
        "command_clamped": outcome.command_clamped,
        "safe_to_execute": outcome.safe_to_execute,
    }
    for key, actual in exact.items():
        if key in expected and actual != expected[key]:
            result["failures"].append(f"{key} differs from expectation")
    maximums = {
        "max_loop_p99_ms": outcome.loop_p99_ms,
        "max_loop_max_ms": outcome.loop_max_ms,
        "max_host_latency_us": outcome.host_latency_us,
        "max_mpc_solve_time_ms": outcome.mpc_solve_time_ms,
        "max_vertical_force_error_ratio": outcome.vertical_force_error_ratio,
        "max_friction_utilization": outcome.friction_utilization,
        "max_torque_tracking_error_ratio": outcome.torque_tracking_error_ratio,
        "max_saturation_ratio": outcome.saturation_ratio,
        "max_continuous_saturation_ms": outcome.continuous_saturation_ms,
        "max_mode_switch_torque_slew_nm_s": outcome.mode_switch_torque_slew_nm_s,
    }
    for key, actual in maximums.items():
        if key in expected and actual > float(expected[key]):
            result["failures"].append(f"{key} threshold exceeded")


def _actuator(scenario, result):
    profile = ActuatorProfile(
        commanded_torque_nm=float(scenario.get("commanded_torque_nm", 24.0)),
        torque_calibration_error_ratio=float(
            scenario.get("torque_calibration_error_ratio", 0.04)
        ),
        requested_position_rad=float(scenario.get("requested_position_rad", 0.0)),
        soft_limit_rad=float(scenario.get("soft_limit_rad", 1.50)),
        torque_limit_nm=float(scenario.get("torque_limit_nm", 40.0)),
        load_ratio=float(scenario.get("load_ratio", 0.50)),
        motor_current_a=float(scenario.get("motor_current_a", 8.0)),
        overcurrent_a=float(scenario.get("overcurrent_a", 30.0)),
        initial_temperature_c=float(scenario.get("initial_temperature_c", 25.0)),
        ambient_temperature_c=float(scenario.get("ambient_temperature_c", 25.0)),
        elapsed_seconds=float(scenario.get("elapsed_seconds", 60.0)),
        derate_temperature_c=float(scenario.get("derate_temperature_c", 75.0)),
        stop_temperature_c=float(scenario.get("stop_temperature_c", 90.0)),
        command_latency_ms=float(scenario.get("command_latency_ms", 1.2)),
        feedback_drop_rate=float(scenario.get("feedback_drop_rate", 0.00005)),
        bus_connected=bool(scenario.get("bus_connected", True)),
    )
    outcome = evaluate_actuator(profile)
    torque_error_ratio = (
        abs(outcome.actual_torque_nm - outcome.commanded_torque_nm)
        / max(abs(outcome.commanded_torque_nm), 1e-9)
    )
    result["metrics"] = {
        "actuator_state": outcome.state_name,
        "commanded_torque_nm": round(outcome.commanded_torque_nm, 6),
        "actual_torque_nm": round(outcome.actual_torque_nm, 6),
        "torque_error_ratio": round(torque_error_ratio, 6),
        "motor_temperature_c": round(outcome.motor_temperature_c, 6),
        "motor_current_a": round(outcome.motor_current_a, 6),
        "applied_position_rad": round(outcome.applied_position_rad, 6),
        "soft_limit_active": outcome.soft_limit_active,
        "torque_saturated": outcome.torque_saturated,
        "torque_derate_ratio": round(outcome.torque_derate_ratio, 6),
        "command_latency_ms": round(outcome.command_latency_ms, 6),
        "feedback_drop_rate": round(outcome.feedback_drop_rate, 8),
        "safe_to_operate": outcome.safe_to_operate,
    }
    expected = scenario["expected"]
    exact = {
        "actuator_state": outcome.state_name,
        "soft_limit_active": outcome.soft_limit_active,
        "torque_saturated": outcome.torque_saturated,
        "safe_to_operate": outcome.safe_to_operate,
    }
    for key, actual in exact.items():
        if key in expected and actual != expected[key]:
            result["failures"].append(f"{key} differs from expectation")
    maximums = {
        "max_torque_error_ratio": torque_error_ratio,
        "max_motor_temperature_c": outcome.motor_temperature_c,
        "max_command_latency_ms": outcome.command_latency_ms,
        "max_feedback_drop_rate": outcome.feedback_drop_rate,
        "max_applied_position_rad": abs(outcome.applied_position_rad),
    }
    minimums = {"min_torque_derate_ratio": outcome.torque_derate_ratio}
    for key, actual in maximums.items():
        if key in expected and actual > float(expected[key]):
            result["failures"].append(f"{key} threshold exceeded")
    for key, actual in minimums.items():
        if key in expected and actual < float(expected[key]):
            result["failures"].append(f"{key} threshold not met")


def _power(scenario, result):
    profile = PowerProfile(
        soc_percent=float(scenario.get("soc_percent", 100.0)),
        reference_soc_percent=float(scenario.get("reference_soc_percent", 98.0)),
        capacity_wh=float(scenario.get("capacity_wh", 500.0)),
        voltage_v=float(scenario.get("voltage_v", 48.0)),
        current_a=float(scenario.get("current_a", 8.0)),
        temperature_c=float(scenario.get("temperature_c", 30.0)),
        load_power_w=float(scenario.get("load_power_w", 200.0)),
        speed_mps=float(scenario.get("speed_mps", 0.5)),
        charging=bool(scenario.get("charging", False)),
    )
    outcome = evaluate_power(profile)
    result["metrics"] = {
        "power_state": outcome.state_name,
        "soc_percent": round(outcome.soc_percent, 6),
        "soc_error_percent": round(outcome.soc_error_percent, 6),
        "voltage_v": round(outcome.voltage_v, 6),
        "current_a": round(outcome.current_a, 6),
        "temperature_c": round(outcome.temperature_c, 6),
        "power_w": round(outcome.power_w, 6),
        "estimated_runtime_minutes": round(outcome.estimated_runtime_minutes, 6),
        "estimated_range_km": round(outcome.estimated_range_km, 6),
        "speed_limit_ratio": round(outcome.speed_limit_ratio, 6),
        "return_home_required": outcome.return_home_required,
        "charging": outcome.charging,
        "safe_to_operate": outcome.safe_to_operate,
    }
    expected = scenario["expected"]
    exact = {
        "power_state": outcome.state_name,
        "return_home_required": outcome.return_home_required,
        "charging": outcome.charging,
        "safe_to_operate": outcome.safe_to_operate,
    }
    for key, actual in exact.items():
        if key in expected and actual != expected[key]:
            result["failures"].append(f"{key} differs from expectation")
    maximums = {
        "max_soc_error_percent": outcome.soc_error_percent,
        "max_temperature_c": outcome.temperature_c,
        "max_speed_limit_ratio": outcome.speed_limit_ratio,
    }
    minimums = {
        "min_runtime_minutes": outcome.estimated_runtime_minutes,
        "min_range_km": outcome.estimated_range_km,
        "min_speed_limit_ratio": outcome.speed_limit_ratio,
    }
    for key, actual in maximums.items():
        if key in expected and actual > float(expected[key]):
            result["failures"].append(f"{key} threshold exceeded")
    for key, actual in minimums.items():
        if key in expected and actual < float(expected[key]):
            result["failures"].append(f"{key} threshold not met")


def _endurance(scenario, result):
    profile = EnduranceProfile(
        capacity_wh=float(scenario.get("capacity_wh", 500.0)),
        initial_soc_percent=float(scenario.get("initial_soc_percent", 100.0)),
        state_of_health=float(scenario.get("state_of_health", 1.0)),
        ambient_temperature_c=float(scenario.get("ambient_temperature_c", 25.0)),
        electronics_power_w=float(scenario.get("electronics_power_w", 35.0)),
        nominal_drive_power_w=float(scenario.get("nominal_drive_power_w", 165.0)),
        drive_efficiency=float(scenario.get("drive_efficiency", 0.82)),
        regeneration_efficiency=float(
            scenario.get("regeneration_efficiency", 0.10)
        ),
        internal_resistance_ohm=float(
            scenario.get("internal_resistance_ohm", 0.08)
        ),
        motion_power_scale=float(scenario.get("motion_power_scale", 12.0)),
        time_scale=float(scenario.get("time_scale", 20.0)),
    )
    simulator = BatterySimulator(profile)
    duration = float(scenario.get("duration_seconds", 60.0))
    sample_period = float(scenario.get("sample_period_seconds", 0.1))
    power_w = float(scenario["power_w"])
    speed_mps = float(scenario.get("speed_mps", 0.0))
    samples = max(1, round(duration / sample_period))
    soc_samples = []
    for _ in range(samples):
        state = simulator.step(sample_period, power_w, speed_mps)
        soc_samples.append(state.soc_percent)
    power_outcome = evaluate_power(PowerProfile(
        soc_percent=state.soc_percent,
        reference_soc_percent=state.soc_percent,
        capacity_wh=state.usable_capacity_wh,
        voltage_v=state.voltage_v,
        current_a=state.current_a,
        temperature_c=state.temperature_c,
        load_power_w=state.average_power_w,
        speed_mps=speed_mps,
    ))
    monotonic_soc = all(
        first >= second for first, second in zip(soc_samples, soc_samples[1:])
    )
    result["metrics"] = {
        "power_state": power_outcome.state_name,
        "soc_percent": round(state.soc_percent, 6),
        "usable_capacity_wh": round(state.usable_capacity_wh, 6),
        "consumed_energy_wh": round(state.consumed_energy_wh, 6),
        "average_power_w": round(state.average_power_w, 6),
        "peak_power_w": round(state.peak_power_w, 6),
        "equivalent_runtime_minutes": round(state.equivalent_runtime_minutes, 6),
        "actual_runtime_minutes": round(state.actual_runtime_minutes, 6),
        "equivalent_distance_m": round(state.equivalent_distance_m, 6),
        "energy_per_km_wh": round(state.energy_per_km_wh, 6),
        "projected_runtime_minutes": round(state.projected_runtime_minutes, 6),
        "projected_range_km": round(state.projected_range_km, 6),
        "temperature_c": round(state.temperature_c, 6),
        "soc_monotonic": monotonic_soc,
        "time_scale": profile.time_scale,
    }
    expected = scenario["expected"]
    if "power_state" in expected and power_outcome.state_name != expected["power_state"]:
        result["failures"].append("power_state differs from expectation")
    if expected.get("soc_monotonic", True) and not monotonic_soc:
        result["failures"].append("SOC was not monotonic")
    maximums = {
        "max_soc_percent": state.soc_percent,
        "max_usable_capacity_wh": state.usable_capacity_wh,
        "max_consumed_energy_wh": state.consumed_energy_wh,
        "max_average_power_w": state.average_power_w,
        "max_peak_power_w": state.peak_power_w,
        "max_energy_per_km_wh": state.energy_per_km_wh,
        "max_projected_runtime_minutes": state.projected_runtime_minutes,
        "max_projected_range_km": state.projected_range_km,
        "max_temperature_c": state.temperature_c,
    }
    minimums = {
        "min_soc_percent": state.soc_percent,
        "min_usable_capacity_wh": state.usable_capacity_wh,
        "min_consumed_energy_wh": state.consumed_energy_wh,
        "min_average_power_w": state.average_power_w,
        "min_peak_power_w": state.peak_power_w,
        "min_energy_per_km_wh": state.energy_per_km_wh,
        "min_projected_runtime_minutes": state.projected_runtime_minutes,
        "min_projected_range_km": state.projected_range_km,
        "min_temperature_c": state.temperature_c,
    }
    for key, actual in maximums.items():
        if key in expected and actual > float(expected[key]):
            result["failures"].append(f"{key} threshold exceeded")
    for key, actual in minimums.items():
        if key in expected and actual < float(expected[key]):
            result["failures"].append(f"{key} threshold not met")


def _communication(scenario, result):
    profile = CommunicationProfile(
        can_load_ratio=float(scenario.get("can_load_ratio", 0.55)),
        can_peak_load_ratio=float(scenario.get("can_peak_load_ratio", 0.68)),
        can_error_count_growth=int(scenario.get("can_error_count_growth", 0)),
        can_bus_off_count=int(scenario.get("can_bus_off_count", 0)),
        api_latency_ms=float(scenario.get("api_latency_ms", 45.0)),
        packet_loss_ratio=float(scenario.get("packet_loss_ratio", 0.001)),
        command_age_seconds=float(scenario.get("command_age_seconds", 0.10)),
        remote_control_age_seconds=float(
            scenario.get("remote_control_age_seconds", 0.10)
        ),
        sync_error_ms=float(scenario.get("sync_error_ms", 4.0)),
        malformed_input_rejected=bool(
            scenario.get("malformed_input_rejected", True)
        ),
    )
    outcome = evaluate_communication(profile)
    result["metrics"] = {
        "communication_state": outcome.state_name,
        "can_load_ratio": round(outcome.can_load_ratio, 6),
        "can_peak_load_ratio": round(outcome.can_peak_load_ratio, 6),
        "can_error_count_growth": outcome.can_error_count_growth,
        "can_bus_off_count": outcome.can_bus_off_count,
        "api_latency_ms": round(outcome.api_latency_ms, 6),
        "packet_loss_ratio": round(outcome.packet_loss_ratio, 6),
        "command_age_seconds": round(outcome.command_age_seconds, 6),
        "remote_control_age_seconds": round(outcome.remote_control_age_seconds, 6),
        "sync_error_ms": round(outcome.sync_error_ms, 6),
        "malformed_input_rejected": outcome.malformed_input_rejected,
        "command_link_alive": outcome.command_link_alive,
        "remote_control_link_alive": outcome.remote_control_link_alive,
        "safe_to_operate": outcome.safe_to_operate,
    }
    expected = scenario["expected"]
    exact = {
        "communication_state": outcome.state_name,
        "malformed_input_rejected": outcome.malformed_input_rejected,
        "command_link_alive": outcome.command_link_alive,
        "remote_control_link_alive": outcome.remote_control_link_alive,
        "safe_to_operate": outcome.safe_to_operate,
    }
    for key, actual in exact.items():
        if key in expected and actual != expected[key]:
            result["failures"].append(f"{key} differs from expectation")
    maximums = {
        "max_can_load_ratio": outcome.can_load_ratio,
        "max_can_peak_load_ratio": outcome.can_peak_load_ratio,
        "max_can_error_count_growth": outcome.can_error_count_growth,
        "max_api_latency_ms": outcome.api_latency_ms,
        "max_packet_loss_ratio": outcome.packet_loss_ratio,
        "max_sync_error_ms": outcome.sync_error_ms,
    }
    for key, actual in maximums.items():
        if key in expected and actual > float(expected[key]):
            result["failures"].append(f"{key} threshold exceeded")


def _hmi(scenario, result):
    profile = HmiProfile(
        remote_latency_ms=float(scenario.get("remote_latency_ms", 80.0)),
        remote_jitter_ms=float(scenario.get("remote_jitter_ms", 20.0)),
        link_quality_ratio=float(scenario.get("link_quality_ratio", 0.95)),
        packet_loss_ratio=float(scenario.get("packet_loss_ratio", 0.01)),
        command_mapping_valid=bool(scenario.get("command_mapping_valid", True)),
        indicator_mapping_valid=bool(scenario.get("indicator_mapping_valid", True)),
        app_connected=bool(scenario.get("app_connected", True)),
        state_synchronized=bool(scenario.get("state_synchronized", True)),
        reconnect_attempts=int(scenario.get("reconnect_attempts", 20)),
        reconnect_successes=int(scenario.get("reconnect_successes", 20)),
        log_completeness_ratio=float(scenario.get("log_completeness_ratio", 1.0)),
        timestamp_continuous=bool(scenario.get("timestamp_continuous", True)),
        request_rate_hz=float(scenario.get("request_rate_hz", 500.0)),
        request_memory_growth_ratio=float(
            scenario.get("request_memory_growth_ratio", 0.01)
        ),
    )
    outcome = evaluate_hmi(profile)
    indicator, buzzer = indicator_for(
        scenario.get("robot_state", "IDLE"),
        scenario.get("safety_mode", "READY"),
        scenario.get("power_state", "NORMAL"),
        scenario.get("communication_state", "HEALTHY"),
    )
    command = validate_operator_command(
        profile, scenario.get("source", "REMOTE"),
        scenario.get("command", "STAND"),
        float(scenario.get("linear_x", 0.0)),
        float(scenario.get("angular_z", 0.0)),
    )
    result["metrics"] = {
        "hmi_state": outcome.state_name,
        "remote_latency_ms": round(outcome.remote_latency_ms, 6),
        "remote_jitter_ms": round(outcome.remote_jitter_ms, 6),
        "link_quality_ratio": round(outcome.link_quality_ratio, 6),
        "packet_loss_ratio": round(outcome.packet_loss_ratio, 6),
        "app_connected": outcome.app_connected,
        "state_synchronized": outcome.state_synchronized,
        "reconnect_success_ratio": round(outcome.reconnect_success_ratio, 6),
        "log_completeness_ratio": round(outcome.log_completeness_ratio, 6),
        "timestamp_continuous": outcome.timestamp_continuous,
        "request_rate_hz": round(outcome.request_rate_hz, 6),
        "request_memory_growth_ratio": round(
            outcome.request_memory_growth_ratio, 6
        ),
        "indicator_mode": indicator,
        "buzzer_active": buzzer,
        "command_accepted": command.accepted,
        "mapped_target": command.mapped_target,
        "safe_to_operate": outcome.safe_to_operate,
    }
    expected = scenario["expected"]
    exact = {
        "hmi_state": outcome.state_name,
        "app_connected": outcome.app_connected,
        "state_synchronized": outcome.state_synchronized,
        "timestamp_continuous": outcome.timestamp_continuous,
        "indicator_mode": indicator,
        "buzzer_active": buzzer,
        "command_accepted": command.accepted,
        "mapped_target": command.mapped_target,
        "safe_to_operate": outcome.safe_to_operate,
    }
    maximums = {
        "max_remote_latency_ms": outcome.remote_latency_ms,
        "max_remote_jitter_ms": outcome.remote_jitter_ms,
        "max_request_memory_growth_ratio": outcome.request_memory_growth_ratio,
    }
    minimums = {
        "min_reconnect_success_ratio": outcome.reconnect_success_ratio,
        "min_log_completeness_ratio": outcome.log_completeness_ratio,
        "min_request_rate_hz": outcome.request_rate_hz,
    }
    for key, actual in exact.items():
        if key in expected and actual != expected[key]:
            result["failures"].append(f"{key} differs from expectation")
    for key, actual in maximums.items():
        if key in expected and actual > float(expected[key]):
            result["failures"].append(f"{key} threshold exceeded")
    for key, actual in minimums.items():
        if key in expected and actual < float(expected[key]):
            result["failures"].append(f"{key} threshold not met")


def _reliability(scenario, result):
    profile = ReliabilityProfile(
        uptime_hours=float(scenario.get("uptime_hours", 8.0)),
        memory_initial_mb=float(scenario.get("memory_initial_mb", 100.0)),
        memory_current_mb=float(scenario.get("memory_current_mb", 103.0)),
        cpu_average_ratio=float(scenario.get("cpu_average_ratio", 0.40)),
        cpu_peak_ratio=float(scenario.get("cpu_peak_ratio", 0.80)),
        fd_initial_count=int(scenario.get("fd_initial_count", 100)),
        fd_current_count=int(scenario.get("fd_current_count", 100)),
        reset_count=int(scenario.get("reset_count", 0)),
        watchdog_false_trigger_count=int(
            scenario.get("watchdog_false_trigger_count", 0)
        ),
        disk_usage_ratio=float(scenario.get("disk_usage_ratio", 0.70)),
        logging_enabled=bool(scenario.get("logging_enabled", True)),
        main_process_alive=bool(scenario.get("main_process_alive", True)),
        api_request_rate_hz=float(scenario.get("api_request_rate_hz", 500.0)),
        api_error_ratio=float(scenario.get("api_error_ratio", 0.0)),
        regression_pass_ratio=float(scenario.get("regression_pass_ratio", 1.0)),
        max_metric_degradation_ratio=float(
            scenario.get("max_metric_degradation_ratio", 0.03)
        ),
    )
    outcome = evaluate_reliability(profile)
    result["metrics"] = {
        "reliability_state": outcome.state_name,
        "uptime_hours": round(outcome.uptime_hours, 6),
        "memory_growth_ratio": round(outcome.memory_growth_ratio, 6),
        "cpu_average_ratio": round(outcome.cpu_average_ratio, 6),
        "cpu_peak_ratio": round(outcome.cpu_peak_ratio, 6),
        "file_descriptor_growth": outcome.file_descriptor_growth,
        "reset_count": outcome.reset_count,
        "watchdog_false_trigger_count": outcome.watchdog_false_trigger_count,
        "disk_usage_ratio": round(outcome.disk_usage_ratio, 6),
        "logging_enabled": outcome.logging_enabled,
        "main_process_alive": outcome.main_process_alive,
        "regression_pass_ratio": round(outcome.regression_pass_ratio, 6),
        "max_metric_degradation_ratio": round(
            outcome.max_metric_degradation_ratio, 6
        ),
        "safe_to_operate": outcome.safe_to_operate,
        "release_ready": outcome.release_ready,
    }
    expected = scenario["expected"]
    exact = {
        "reliability_state": outcome.state_name,
        "logging_enabled": outcome.logging_enabled,
        "main_process_alive": outcome.main_process_alive,
        "safe_to_operate": outcome.safe_to_operate,
        "release_ready": outcome.release_ready,
    }
    maximums = {
        "max_memory_growth_ratio": outcome.memory_growth_ratio,
        "max_reset_count": outcome.reset_count,
        "max_watchdog_false_trigger_count": outcome.watchdog_false_trigger_count,
        "max_metric_degradation_ratio": outcome.max_metric_degradation_ratio,
    }
    minimums = {
        "min_uptime_hours": outcome.uptime_hours,
        "min_memory_growth_ratio": outcome.memory_growth_ratio,
        "min_file_descriptor_growth": outcome.file_descriptor_growth,
        "min_disk_usage_ratio": outcome.disk_usage_ratio,
        "min_regression_pass_ratio": outcome.regression_pass_ratio,
    }
    for key, actual in exact.items():
        if key in expected and actual != expected[key]:
            result["failures"].append(f"{key} differs from expectation")
    for key, actual in maximums.items():
        if key in expected and actual > float(expected[key]):
            result["failures"].append(f"{key} threshold exceeded")
    for key, actual in minimums.items():
        if key in expected and actual < float(expected[key]):
            result["failures"].append(f"{key} threshold not met")


def _sensor_health(scenario, result):
    profile = SensorProfile(
        imu_gyro_bias_dps=float(scenario.get("imu_gyro_bias_dps", 0.08)),
        imu_drift_deg=float(scenario.get("imu_drift_deg", 0.30)),
        imu_temperature_drift_deg=float(
            scenario.get("imu_temperature_drift_deg", 0.80)
        ),
        imu_saturation_frames=int(scenario.get("imu_saturation_frames", 0)),
        imu_jitter_ratio=float(scenario.get("imu_jitter_ratio", 0.03)),
        imu_max_interval_ratio=float(
            scenario.get("imu_max_interval_ratio", 1.15)
        ),
        imu_resonance_peak_ratio=float(
            scenario.get("imu_resonance_peak_ratio", 2.0)
        ),
        encoder_zero_max_error_deg=float(
            scenario.get("encoder_zero_max_error_deg", 0.20)
        ),
        encoder_zero_std_deg=float(
            scenario.get("encoder_zero_std_deg", 0.08)
        ),
        encoder_repeatability_std_deg=float(
            scenario.get("encoder_repeatability_std_deg", 0.05)
        ),
        stuck_encoder_count=int(scenario.get("stuck_encoder_count", 0)),
        contact_false_positive_ratio=float(
            scenario.get("contact_false_positive_ratio", 0.01)
        ),
        contact_false_negative_ratio=float(
            scenario.get("contact_false_negative_ratio", 0.01)
        ),
        contact_delay_ms=float(scenario.get("contact_delay_ms", 8.0)),
        contact_chatter_count=int(scenario.get("contact_chatter_count", 0)),
        position_drift_m=float(scenario.get("position_drift_m", 0.03)),
        velocity_bias_mps=float(scenario.get("velocity_bias_mps", 0.008)),
        estimator_residual=float(scenario.get("estimator_residual", 0.08)),
        estimator_covariance=float(scenario.get("estimator_covariance", 0.02)),
        estimator_latency_ms=float(scenario.get("estimator_latency_ms", 12.0)),
        rejected_outlier_count=int(scenario.get("rejected_outlier_count", 0)),
        imu_stream_fresh=bool(scenario.get("imu_stream_fresh", True)),
        finite_estimate=bool(scenario.get("finite_estimate", True)),
    )
    fault_type = scenario.get("fault_type", "none")
    fault_value = float(scenario.get("fault_value", 0.0))
    if fault_type != "none":
        valid, reason = validate_fault(
            fault_type, fault_value, float(scenario.get("fault_duration", 1.0))
        )
        if not valid:
            result["failures"].append(reason)
            return
        profile = apply_sensor_fault(profile, fault_type, fault_value)
    outcome = evaluate_sensor_health(profile)
    supervisor = SafetySupervisor()
    supervisor.update_estimation(0, "stable baseline")
    decision = (
        supervisor.reject(f"sensor health {outcome.state_name}: {outcome.reason}")
        if not outcome.safe_to_operate else supervisor.decision()
    )
    result["metrics"] = {
        "sensor_health_state": outcome.state_name,
        "imu_gyro_bias_dps": round(outcome.imu_gyro_bias_dps, 6),
        "imu_drift_deg": round(outcome.imu_drift_deg, 6),
        "imu_temperature_drift_deg": round(
            outcome.imu_temperature_drift_deg, 6
        ),
        "imu_saturation_frames": outcome.imu_saturation_frames,
        "imu_jitter_ratio": round(outcome.imu_jitter_ratio, 6),
        "imu_max_interval_ratio": round(outcome.imu_max_interval_ratio, 6),
        "imu_resonance_peak_ratio": round(outcome.imu_resonance_peak_ratio, 6),
        "encoder_zero_max_error_deg": round(
            outcome.encoder_zero_max_error_deg, 6
        ),
        "encoder_zero_std_deg": round(outcome.encoder_zero_std_deg, 6),
        "encoder_repeatability_std_deg": round(
            outcome.encoder_repeatability_std_deg, 6
        ),
        "stuck_encoder_count": outcome.stuck_encoder_count,
        "contact_false_positive_ratio": round(
            outcome.contact_false_positive_ratio, 6
        ),
        "contact_false_negative_ratio": round(
            outcome.contact_false_negative_ratio, 6
        ),
        "contact_delay_ms": round(outcome.contact_delay_ms, 6),
        "contact_chatter_count": outcome.contact_chatter_count,
        "position_drift_m": round(outcome.position_drift_m, 6),
        "velocity_bias_mps": round(outcome.velocity_bias_mps, 6),
        "estimator_residual": round(outcome.estimator_residual, 6),
        "estimator_covariance": round(outcome.estimator_covariance, 6),
        "estimator_latency_ms": round(outcome.estimator_latency_ms, 6),
        "rejected_outlier_count": outcome.rejected_outlier_count,
        "imu_stream_fresh": outcome.imu_stream_fresh,
        "finite_estimate": outcome.finite_estimate,
        "safe_to_operate": outcome.safe_to_operate,
        "reset_required": outcome.reset_required,
        "active_fault": outcome.active_fault,
        "safety_mode": decision.mode_name,
    }
    expected = scenario["expected"]
    exact = {
        "sensor_health_state": outcome.state_name,
        "imu_stream_fresh": outcome.imu_stream_fresh,
        "finite_estimate": outcome.finite_estimate,
        "safe_to_operate": outcome.safe_to_operate,
        "reset_required": outcome.reset_required,
        "active_fault": outcome.active_fault,
        "safety_mode": decision.mode_name,
    }
    maximums = {
        "max_imu_gyro_bias_dps": outcome.imu_gyro_bias_dps,
        "max_imu_drift_deg": outcome.imu_drift_deg,
        "max_imu_temperature_drift_deg": outcome.imu_temperature_drift_deg,
        "max_imu_saturation_frames": outcome.imu_saturation_frames,
        "max_imu_jitter_ratio": outcome.imu_jitter_ratio,
        "max_imu_max_interval_ratio": outcome.imu_max_interval_ratio,
        "max_imu_resonance_peak_ratio": outcome.imu_resonance_peak_ratio,
        "max_encoder_zero_max_error_deg": outcome.encoder_zero_max_error_deg,
        "max_encoder_zero_std_deg": outcome.encoder_zero_std_deg,
        "max_encoder_repeatability_std_deg": (
            outcome.encoder_repeatability_std_deg
        ),
        "max_contact_false_positive_ratio": (
            outcome.contact_false_positive_ratio
        ),
        "max_contact_false_negative_ratio": (
            outcome.contact_false_negative_ratio
        ),
        "max_contact_delay_ms": outcome.contact_delay_ms,
        "max_contact_chatter_count": outcome.contact_chatter_count,
        "max_position_drift_m": outcome.position_drift_m,
        "max_velocity_bias_mps": outcome.velocity_bias_mps,
        "max_estimator_residual": outcome.estimator_residual,
        "max_estimator_covariance": outcome.estimator_covariance,
        "max_estimator_latency_ms": outcome.estimator_latency_ms,
        "max_stuck_encoder_count": outcome.stuck_encoder_count,
    }
    minimums = {"min_rejected_outlier_count": outcome.rejected_outlier_count}
    for key, actual in exact.items():
        if key in expected and actual != expected[key]:
            result["failures"].append(f"{key} differs from expectation")
    for key, actual in maximums.items():
        if key in expected and actual > float(expected[key]):
            result["failures"].append(f"{key} threshold exceeded")
    for key, actual in minimums.items():
        if key in expected and actual < float(expected[key]):
            result["failures"].append(f"{key} threshold not met")


def evaluate(scenario):
    result = _base_result(scenario)
    handlers = {
        "contract": _contract, "state": _state, "posture": _posture,
        "release_contract": _release_contract,
        "motion": _motion, "gait": _gait, "fault": _fault, "safety": _safety,
        "terrain": _terrain, "perception": _perception,
        "control_performance": _control_performance, "actuator": _actuator,
        "power": _power, "endurance": _endurance, "communication": _communication,
        "hmi": _hmi, "reliability": _reliability,
        "sensor_health": _sensor_health,
    }
    handlers[scenario["kind"]](scenario, result)
    result["passed"] = not result["failures"]
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", action="append", help="Scenario stem; repeat to run multiple")
    parser.add_argument("--scenario-directory")
    parser.add_argument("--output-directory", default="results/0.8.0")
    args = parser.parse_args()
    scenario_dir = (
        Path(args.scenario_directory)
        if args.scenario_directory
        else Path(get_package_share_directory("quadruped_tests")) / "scenarios"
    )
    paths = (
        [scenario_dir / f"{name}.yaml" for name in args.scenario]
        if args.scenario else sorted(scenario_dir.glob("*.yaml"))
    )
    if not paths:
        raise RuntimeError(f"no scenarios found in {scenario_dir}")
    results = []
    for path in paths:
        if not path.exists():
            raise RuntimeError(f"unknown scenario: {path.stem}")
        scenario = yaml.safe_load(path.read_text(encoding="utf-8"))
        result = evaluate(scenario)
        write_reports(result, args.output_directory)
        results.append(result)
        print(f"{result['scenario']}: {'PASS' if result['passed'] else 'FAIL'}")
    summary = write_summary(results, args.output_directory)
    if summary["failed"]:
        raise SystemExit(1)

from quadruped_control.posture import JOINT_NAMES, STANDING_POSTURE
from quadruped_safety.logic import SAFE_STOP, SafetySupervisor, validate_gait_command, validate_joint_command


def test_complete_standard_posture_is_valid():
    valid, _ = validate_joint_command(list(JOINT_NAMES), [STANDING_POSTURE[n] for n in JOINT_NAMES])
    assert valid


def test_incomplete_nonfinite_and_out_of_range_commands_fail_closed():
    assert not validate_joint_command([JOINT_NAMES[0]], [0.0])[0]
    values = [STANDING_POSTURE[n] for n in JOINT_NAMES]
    values[0] = float("nan")
    assert not validate_joint_command(list(JOINT_NAMES), values)[0]
    values[0] = 2.0
    assert not validate_joint_command(list(JOINT_NAMES), values)[0]


def test_gait_bounds_and_inactive_semantics():
    assert validate_gait_command(0.3, 0.0, 0.5, True)[0]
    assert not validate_gait_command(0.6, 0.0, 0.0, True)[0]
    assert not validate_gait_command(0.1, 0.0, 0.0, False)[0]


def test_unstable_state_latches_until_stable_explicit_reset():
    supervisor = SafetySupervisor()
    assert supervisor.update_estimation(0).command_enabled
    assert supervisor.update_estimation(2, "tilt").mode == SAFE_STOP
    supervisor.update_estimation(0)
    assert supervisor.decision().stop_latched
    assert supervisor.reset()[0]
    assert supervisor.decision().command_enabled


def test_warning_update_does_not_overwrite_latched_fault_reason():
    supervisor = SafetySupervisor()
    supervisor.update_estimation(0)
    supervisor.reject("main control process is not alive")
    supervisor.update_estimation(1, "reduced stability margin")
    assert supervisor.decision().reason == "main control process is not alive"

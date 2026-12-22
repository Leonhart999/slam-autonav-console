import math

from quadruped_reliability.model import (
    ReliabilityProfile, evaluate_reliability, validate_profile,
)


def test_nominal_long_run_is_release_ready():
    outcome = evaluate_reliability(ReliabilityProfile())
    assert outcome.state_name == "NORMAL"
    assert outcome.memory_growth_ratio == 0.03
    assert outcome.safe_to_operate and outcome.release_ready


def test_resource_leak_and_watchdog_false_trigger_block_release():
    leak = evaluate_reliability(ReliabilityProfile(
        memory_current_mb=110.0, fd_current_count=120,
    ))
    watchdog = evaluate_reliability(ReliabilityProfile(watchdog_false_trigger_count=1))
    assert leak.state_name == "DEGRADED" and not leak.release_ready
    assert watchdog.state_name == "DEGRADED" and not watchdog.release_ready


def test_storage_full_degrades_gracefully():
    outcome = evaluate_reliability(ReliabilityProfile(
        disk_usage_ratio=1.0, logging_enabled=False,
    ))
    assert outcome.state_name == "DEGRADED"
    assert outcome.safe_to_operate and not outcome.release_ready


def test_main_process_crash_fails_closed():
    outcome = evaluate_reliability(ReliabilityProfile(main_process_alive=False))
    assert outcome.state_name == "UNSAFE"
    assert not outcome.safe_to_operate and not outcome.release_ready


def test_regression_gate_and_nonfinite_profile():
    outcome = evaluate_reliability(ReliabilityProfile(
        regression_pass_ratio=0.99, max_metric_degradation_ratio=0.06,
    ))
    assert outcome.state_name == "DEGRADED" and not outcome.release_ready
    assert not validate_profile(ReliabilityProfile(cpu_peak_ratio=math.inf))[0]

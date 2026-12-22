import math

import pytest

from quadruped_power.endurance import (
    BatterySimulator, EnduranceProfile, estimate_power,
    temperature_capacity_ratio, validate_endurance_profile,
)


def test_joint_effort_velocity_power_uses_drive_and_regeneration_efficiency():
    profile = EnduranceProfile(electronics_power_w=30.0)
    estimate = estimate_power(profile, velocities=(2.0, -1.0), efforts=(10.0, 5.0))
    assert estimate.source == "joint_effort_velocity"
    assert estimate.mechanical_power_w == pytest.approx(20.0)
    assert estimate.recovered_power_w == pytest.approx(0.5)
    assert estimate.electrical_power_w == pytest.approx(30.0 + 20.0 / 0.82 - 0.5)


def test_missing_effort_uses_joint_velocity_proxy_and_motion_floor():
    profile = EnduranceProfile(nominal_drive_power_w=165.0)
    estimate = estimate_power(profile, velocities=(0.5,) * 12, motion_active=True)
    assert estimate.source == "joint_velocity_proxy"
    assert estimate.electrical_power_w == pytest.approx(200.0)


def test_accelerated_battery_integrates_energy_soc_distance_and_range():
    simulator = BatterySimulator(EnduranceProfile(time_scale=20.0))
    state = simulator.step(60.0, power_w=200.0, speed_mps=0.5)
    assert state.equivalent_runtime_minutes == pytest.approx(20.0)
    assert state.actual_runtime_minutes == pytest.approx(1.0)
    assert state.consumed_energy_wh == pytest.approx(200.0 / 3.0)
    assert state.soc_percent == pytest.approx(86.6666667)
    assert state.equivalent_distance_m == pytest.approx(600.0)
    assert state.actual_distance_m == pytest.approx(30.0)
    assert state.energy_per_km_wh == pytest.approx(111.111111)
    assert state.projected_runtime_minutes == pytest.approx(130.0)
    assert state.projected_range_km == pytest.approx(3.9)


def test_soc_is_monotonic_and_power_has_no_overshoot_in_accounting():
    simulator = BatterySimulator(EnduranceProfile(time_scale=10.0))
    states = [simulator.step(1.0, 250.0, 0.2) for _ in range(100)]
    assert all(first.soc_percent >= second.soc_percent for first, second in zip(states, states[1:]))
    assert states[-1].peak_power_w == pytest.approx(250.0)
    assert states[-1].average_power_w == pytest.approx(250.0)


def test_cold_and_aged_profiles_reduce_usable_capacity():
    nominal = BatterySimulator(EnduranceProfile()).usable_capacity_wh
    cold = BatterySimulator(
        EnduranceProfile(ambient_temperature_c=-10.0)
    ).usable_capacity_wh
    aged = BatterySimulator(EnduranceProfile(state_of_health=0.8)).usable_capacity_wh
    assert nominal == pytest.approx(500.0)
    assert cold == pytest.approx(325.0)
    assert aged == pytest.approx(400.0)
    assert temperature_capacity_ratio(-10.0) == pytest.approx(0.65)


def test_actual_distance_can_come_from_odometry_while_equivalent_distance_is_scaled():
    simulator = BatterySimulator(EnduranceProfile(time_scale=25.0))
    state = simulator.step(2.0, 100.0, speed_mps=0.4, actual_distance_m=0.6)
    assert state.actual_distance_m == pytest.approx(0.6)
    assert state.equivalent_distance_m == pytest.approx(20.0)


def test_invalid_endurance_profile_and_nonfinite_inputs_fail_explicitly():
    valid, reason = validate_endurance_profile(EnduranceProfile(time_scale=0.0))
    assert not valid and "time_scale" in reason
    with pytest.raises(ValueError):
        estimate_power(EnduranceProfile(), velocities=(math.nan,))
    with pytest.raises(ValueError):
        BatterySimulator().step(0.0, 10.0)

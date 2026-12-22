import pytest

from mower_safety.safety_logic import SafetyArbiter, SafetyInputs


@pytest.fixture
def arbiter():
    return SafetyArbiter(0.6, 1.5, 0.05)


def test_safe_commands_are_limited(arbiter):
    decision = arbiter.decide(1.0, -2.0, True, SafetyInputs())

    assert decision.safe is True
    assert decision.linear_velocity == pytest.approx(0.6)
    assert decision.angular_velocity == pytest.approx(-1.5)
    assert decision.blade_enabled is True


@pytest.mark.parametrize(
    ('inputs', 'reason'),
    [
        (SafetyInputs(emergency_stop=True), 'emergency_stop'),
        (SafetyInputs(bumper=True), 'bumper'),
        (SafetyInputs(lifted=True), 'lifted'),
        (SafetyInputs(tilted=True), 'tilted'),
        (SafetyInputs(out_of_bounds=True), 'out_of_bounds'),
        (SafetyInputs(charging=True), 'charging'),
        (SafetyInputs(command_timed_out=True), 'command_timeout'),
        (SafetyInputs(battery_percentage=0.04), 'critical_battery'),
        (
            SafetyInputs(latched=True, latched_reason='lifted'),
            'lifted',
        ),
    ],
)
def test_hazards_stop_drive_and_blade(arbiter, inputs, reason):
    decision = arbiter.decide(0.4, 0.2, True, inputs)

    assert decision.safe is False
    assert decision.linear_velocity == 0.0
    assert decision.angular_velocity == 0.0
    assert decision.blade_enabled is False
    assert decision.stop_reason == reason


def test_non_finite_command_fails_safe(arbiter):
    decision = arbiter.decide(float('nan'), 0.0, True, SafetyInputs())

    assert decision.safe is False
    assert decision.stop_reason == 'invalid_input'


def test_proximity_stops_only_in_commanded_direction(arbiter):
    inputs = SafetyInputs(
        proximity_enabled=True,
        proximity_fresh=True,
        front_distance=0.1,
        rear_distance=1.0,
        left_distance=1.0,
        right_distance=1.0,
    )

    forward = arbiter.decide(0.3, 0.0, True, inputs)
    reverse = arbiter.decide(-0.3, 0.0, True, inputs)

    assert forward.stop_reason == 'obstacle_stop'
    assert forward.blade_enabled is False
    assert reverse.safe is True


def test_stale_proximity_fails_safe_while_moving(arbiter):
    decision = arbiter.decide(
        0.3,
        0.0,
        True,
        SafetyInputs(proximity_enabled=True, proximity_fresh=False),
    )

    assert decision.safe is False
    assert decision.stop_reason == 'proximity_stale'


def test_proximity_slow_zone_scales_velocity(arbiter):
    decision = arbiter.decide(
        0.6,
        0.2,
        True,
        SafetyInputs(
            proximity_enabled=True,
            proximity_fresh=True,
            front_distance=0.29,
            left_distance=1.0,
        ),
    )

    assert decision.safe is True
    assert 0.0 < decision.linear_velocity < 0.6
    assert decision.blade_enabled is True

import math

import pytest

from quadruped_control.command_limiter import MotionCommandLimiter


def test_overspeed_command_is_clamped_symmetrically():
    limiter = MotionCommandLimiter()
    command = limiter.set_target(5.0, -5.0)
    assert command.clamped
    assert command.linear_x == pytest.approx(0.5)
    assert command.angular_z == pytest.approx(-1.0)


def test_step_command_is_slew_limited_without_overshoot():
    limiter = MotionCommandLimiter(max_linear_accel=0.6)
    limiter.set_target(0.5, 0.0)
    samples = [limiter.step(0.02).linear_x for _ in range(100)]
    assert samples[0] == pytest.approx(0.012)
    assert max(samples) == pytest.approx(0.5)
    assert all(first <= second for first, second in zip(samples, samples[1:]))


def test_nonfinite_command_is_rejected_and_reset_clears_motion():
    limiter = MotionCommandLimiter()
    with pytest.raises(ValueError):
        limiter.set_target(math.nan, 0.0)
    limiter.set_target(0.5, 1.0)
    limiter.step(0.1)
    limiter.reset()
    assert limiter.linear_x == limiter.angular_z == 0.0
    assert limiter.target_linear_x == limiter.target_angular_z == 0.0

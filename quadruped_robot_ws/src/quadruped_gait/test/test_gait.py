import math
import pytest

from quadruped_gait.planner import plan_motion
from quadruped_gait.trajectory import gait_targets


def test_motion_plan_is_bounded_and_deterministic():
    plan = plan_motion("TROT", 0.6, speed=0.3)
    assert plan.duration == pytest.approx(2.0)
    with pytest.raises(ValueError):
        plan_motion("TROT", 3.0, speed=0.3)


def test_trot_has_diagonal_contact_pairs():
    _, contacts, _ = gait_targets("TROT", 0.1, 0.3)
    assert contacts["front_left"] == contacts["rear_right"]
    assert contacts["front_right"] == contacts["rear_left"]
    assert contacts["front_left"] != contacts["front_right"]


def test_walk_cycles_all_legs_and_targets_are_finite():
    observed_swing = set()
    for index in range(40):
        targets, contacts, _ = gait_targets("WALK", index / 40.0, 0.2)
        observed_swing.update(leg for leg, active in contacts.items() if not active)
        assert all(math.isfinite(value) for value in targets.values())
    assert observed_swing == {"front_left", "front_right", "rear_left", "rear_right"}


def test_positive_yaw_command_creates_left_right_stride_differential():
    left = []
    right = []
    for index in range(100):
        targets, _, _ = gait_targets("WALK", index / 100.0, 0.2, angular_z=0.5)
        left.append(targets["front_left_hip_flexion"])
        right.append(targets["front_right_hip_flexion"])
    left_excursion = max(left) - min(left)
    right_excursion = max(right) - min(right)
    assert right_excursion > left_excursion


def test_nonfinite_steering_command_is_rejected():
    with pytest.raises(ValueError):
        gait_targets("WALK", 0.1, 0.2, angular_z=math.nan)


def test_negative_speed_reverses_stride_direction():
    forward, _, _ = gait_targets("WALK", 0.1, 0.2)
    reverse, _, _ = gait_targets("WALK", 0.1, -0.2)
    neutral = 0.65
    for leg in ("front_left", "front_right", "rear_left", "rear_right"):
        joint = f"{leg}_hip_flexion"
        assert forward[joint] - neutral == pytest.approx(-(reverse[joint] - neutral))


def test_walk_has_required_support_duty_and_three_leg_support():
    samples = 400
    contact_counts = {leg: 0 for leg in ("front_left", "front_right", "rear_left", "rear_right")}
    three_leg_support = 0
    for index in range(samples):
        _, contacts, _ = gait_targets("WALK", index / samples, 0.2)
        three_leg_support += sum(contacts.values()) >= 3
        for leg, contact in contacts.items():
            contact_counts[leg] += contact
    assert three_leg_support / samples >= 0.90
    assert all(count / samples >= 0.75 for count in contact_counts.values())

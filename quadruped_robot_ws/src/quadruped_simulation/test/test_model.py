import math
import pytest

from quadruped_control.posture import STANDING_POSTURE
from quadruped_simulation.model import Fault, Motion, QuadrupedSilModel, quaternion_from_rpy


def test_joint_state_converges_to_standard_posture():
    model = QuadrupedSilModel(response_rate=10.0)
    for _ in range(100):
        state = model.step(0.02, STANDING_POSTURE)
    assert state.positions["front_left_knee"] == pytest.approx(-1.30, abs=1e-6)


def test_nonfinite_joint_command_is_rejected_at_plant_boundary():
    model = QuadrupedSilModel()
    state = model.step(0.02, {"front_left_knee": float("nan")})
    assert state.positions["front_left_knee"] == 0.0


def test_motion_integrates_pose_deterministically():
    model = QuadrupedSilModel()
    for _ in range(50):
        state = model.step(0.02, {}, motion=Motion(0.2, 0.0, 0.1, True))
    assert state.x == pytest.approx(0.2, abs=0.002)
    assert state.yaw == pytest.approx(0.1, abs=1e-6)


def test_fault_changes_only_requested_sensor_signal():
    model = QuadrupedSilModel()
    state = model.step(0.1, {}, fault=Fault("imu_roll_deg", 8.0))
    assert state.roll_deg == pytest.approx(8.0)
    assert state.pitch_deg == 0.0
    state = model.step(0.1, {}, fault=Fault("front_left_contact_loss"))
    assert not state.contacts["front_left"]
    assert state.contacts["front_right"]


def test_quaternion_is_normalized():
    quaternion = quaternion_from_rpy(8.0, -4.0, 0.7)
    assert math.sqrt(sum(value * value for value in quaternion)) == pytest.approx(1.0)

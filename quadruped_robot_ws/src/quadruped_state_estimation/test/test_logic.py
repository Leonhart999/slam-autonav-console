from quadruped_state_estimation.logic import FALLEN, STABLE, STALE, UNSTABLE, WARNING, classify


def test_nominal_four_contact_posture_is_stable():
    assert classify(0.5, -0.5, 4).state == STABLE


def test_two_contact_trot_support_is_warning_not_failure():
    assert classify(1.0, 1.0, 2).state == WARNING


def test_large_tilt_and_contact_loss_are_fail_closed():
    assert classify(18.0, 0.0, 4).state == UNSTABLE
    assert classify(0.0, 0.0, 1).state == UNSTABLE
    assert classify(40.0, 0.0, 4).state == FALLEN


def test_stale_sensor_has_priority():
    assert classify(0.0, 0.0, 4, imu_fresh=False).state == STALE

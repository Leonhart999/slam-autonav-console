from quadruped_control.control_node import motion_request_allowed


def test_stand_is_allowed_before_first_safety_sample():
    assert motion_request_allowed("STAND", False, False)[0]


def test_active_motion_requires_a_ready_safety_gate():
    allowed, reason = motion_request_allowed("WALK", False, False)
    assert not allowed
    assert reason == "safety state not received"

    allowed, reason = motion_request_allowed("TROT", True, False, "tilt unsafe")
    assert not allowed
    assert "tilt unsafe" in reason

    assert motion_request_allowed("WALK", True, True)[0]

from warehouse_robot_safety.safety_logic import SafetyController


def make_controller():
    return SafetyController(0.6, 1.5, 0.5)


def test_limits_velocity():
    controller = make_controller()
    controller.set_command(2.0, -3.0, 10.0)
    decision = controller.decide(10.1)
    assert decision.linear == 0.6
    assert decision.angular == -1.5
    assert decision.reason == 'command_allowed'


def test_stale_command_is_zero():
    controller = make_controller()
    controller.set_command(0.4, 0.2, 10.0)
    decision = controller.decide(10.6)
    assert decision.linear == 0.0
    assert decision.angular == 0.0
    assert decision.reason == 'command_timeout'


def test_emergency_stop_is_latched():
    controller = make_controller()
    controller.set_command(0.4, 0.2, 10.0)
    controller.set_emergency_stop(True)
    controller.set_emergency_stop(False)
    decision = controller.decide(10.1)
    assert decision.latched
    assert decision.reason == 'safety_latched'


def test_reset_rejected_while_input_active():
    controller = make_controller()
    controller.set_bumper(True)
    assert not controller.reset()
    controller.set_bumper(False)
    assert controller.reset()


def test_external_stop_forces_zero_without_latching():
    controller = make_controller()
    controller.set_command(0.4, 0.2, 10.0)
    controller.set_external_stop('scan_stale')
    decision = controller.decide(10.1)
    assert (decision.linear, decision.angular) == (0.0, 0.0)
    assert decision.reason == 'scan_stale'
    assert not decision.latched


def test_external_stop_blocks_reset_until_input_recovers():
    controller = make_controller()
    controller.set_external_stop('localization_unhealthy')
    assert not controller.reset()
    controller.set_external_stop()
    assert controller.reset()

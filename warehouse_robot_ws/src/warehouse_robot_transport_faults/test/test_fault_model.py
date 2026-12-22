import pytest

from warehouse_robot_transport_faults.fault_model import FaultModel


def configured(fault, value=0.1, seed=7):
    model = FaultModel()
    model.configure('scan', fault, value, seed)
    return model


def test_inactive_model_forwards_without_changes():
    model = FaultModel()
    decision = model.decide('scan')
    assert not decision.drop
    assert decision.delay_sec == 0.0
    assert model.received_count == 0


def test_fixed_delay():
    assert configured('delay', 0.25).decide('scan').delay_sec == 0.25


def test_jitter_is_reproducible():
    first = configured('jitter', 0.5, seed=9)
    second = configured('jitter', 0.5, seed=9)
    assert [first.decide('scan') for _ in range(5)] == [
        second.decide('scan') for _ in range(5)
    ]


def test_probability_one_drops_all():
    model = configured('drop', 1.0)
    assert all(model.decide('scan').drop for _ in range(4))
    assert model.dropped_count == 4


def test_other_target_is_unchanged():
    decision = configured('burst_drop').decide('odom')
    assert not decision.drop


def test_duplicate_decision():
    assert configured('duplicate').decide('scan').duplicate


def test_reorder_delays_alternating_messages():
    model = configured('reorder', 0.25)
    assert model.decide('scan').delay_sec == 0.25
    assert model.decide('scan').delay_sec == 0.0


def test_freeze_reuses_first_message():
    assert configured('freeze').decide('scan').freeze


def test_stamp_offsets_have_direction():
    assert configured('future_stamp', 1.5).decide('scan').stamp_offset_sec == 1.5
    assert configured('past_stamp', 1.5).decide('scan').stamp_offset_sec == -1.5


def test_invalid_value_decision():
    assert configured('invalid_value', 0.0).decide('scan').invalid_value


def test_deactivate_preserves_audit_counters():
    model = configured('burst_drop')
    model.decide('scan')
    model.deactivate()
    assert not model.active
    assert model.fault_type == 'burst_drop'
    assert model.received_count == 1
    assert not model.decide('scan').drop
    assert model.received_count == 1


@pytest.mark.parametrize(
    'target,fault,value',
    [('camera', 'delay', 1.0), ('scan', 'corrupt', 1.0), ('scan', 'drop', 1.1)],
)
def test_invalid_configuration_rejected(target, fault, value):
    with pytest.raises(ValueError):
        FaultModel().configure(target, fault, value, 1)

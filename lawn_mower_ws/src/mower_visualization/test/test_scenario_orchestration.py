import pytest

from mower_visualization.scenario_orchestration import (
    ScenarioAction,
    ScenarioSequence,
)


def test_scenario_runs_fault_then_recovers_once():
    sequence = ScenarioSequence()

    start = sequence.start('temporary_obstacle', 8.0, now=10.0)

    assert start == (ScenarioAction('obstacle', True),)
    assert sequence.active
    assert sequence.remaining(12.5) == pytest.approx(5.5)
    assert sequence.tick(17.9) == ()
    assert sequence.tick(18.0) == (ScenarioAction('obstacle', False),)
    assert not sequence.active
    assert sequence.last_state == 'COMPLETED'
    assert sequence.tick(30.0) == ()


def test_cancel_always_emits_recovery_actions():
    sequence = ScenarioSequence()
    sequence.start('proximity_dropout', 5.0, now=1.0)

    recovery = sequence.cancel()

    assert recovery == (
        ScenarioAction('lidar', True),
        ScenarioAction('ultrasonic', True),
    )
    assert sequence.last_state == 'CANCELLED'
    assert sequence.cancel() == ()


@pytest.mark.parametrize(
    'duration', [0.9, 60.1, float('nan'), float('inf')]
)
def test_invalid_duration_is_rejected(duration):
    sequence = ScenarioSequence()

    with pytest.raises(ValueError):
        sequence.start('rtk_dropout', duration, now=0.0)


def test_unknown_scenario_is_rejected():
    sequence = ScenarioSequence()

    with pytest.raises(ValueError):
        sequence.start('not_registered', 5.0, now=0.0)


def test_parallel_scenarios_are_rejected():
    sequence = ScenarioSequence()
    sequence.start('camera_dropout', 5.0, now=0.0)

    with pytest.raises(RuntimeError):
        sequence.start('lidar_dropout', 5.0, now=1.0)

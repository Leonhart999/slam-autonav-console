import pytest

from mower_voice.events import VoiceEventEngine


def test_obstacle_announces_edges_and_stable_clear():
    engine = VoiceEventEngine(obstacle_clear_stable_sec=0.5)

    assert engine.on_proximity('STOP', now=1.0)[0].event_id == (
        'obstacle_stop'
    )
    assert engine.on_proximity('STOP', now=1.1) == ()
    assert engine.on_proximity('CLEAR', now=2.0) == ()
    assert engine.on_proximity('CLEAR', now=2.4) == ()
    assert engine.on_proximity('CLEAR', now=2.5)[0].event_id == (
        'obstacle_cleared'
    )


def test_battery_announces_once_per_discharge_cycle():
    engine = VoiceEventEngine()

    assert engine.on_battery(0.19)[0].event_id == 'low_battery_return'
    assert engine.on_battery(0.18) == ()
    assert engine.on_battery(0.04)[0].event_id == 'critical_battery'
    assert engine.on_battery(0.03) == ()
    assert engine.on_battery(0.85) == ()
    assert engine.on_battery(0.19)[0].event_id == 'low_battery_return'


def test_simultaneous_safety_events_choose_highest_priority():
    engine = VoiceEventEngine()

    event = engine.on_safety(True, True, True, False)[0]

    assert event.event_id == 'emergency_stop'
    assert engine.on_safety(True, True, True, False) == ()


def test_task_states_are_deduplicated_per_task():
    engine = VoiceEventEngine()

    assert engine.on_mission('task-a', 'MOWING')[0].event_id == (
        'mission_started'
    )
    assert engine.on_mission('task-a', 'MOWING') == ()
    assert engine.on_mission('task-a', 'PAUSED')[0].event_id == (
        'mission_paused'
    )
    assert engine.on_mission('task-a', 'MOWING')[0].event_id == (
        'mission_resumed'
    )
    assert engine.on_mission('task-b', 'MOWING')[0].dedupe_key.endswith(
        'task-b'
    )


def test_replanning_has_a_navigation_announcement():
    engine = VoiceEventEngine()

    event = engine.on_mission('task-a', 'REPLANNING')[0]

    assert event.event_id == 'navigation_replanning'
    assert event.category == 'navigation'


def test_invalid_threshold_order_is_rejected():
    with pytest.raises(ValueError):
        VoiceEventEngine(
            low_battery_threshold=0.05,
            critical_battery_threshold=0.20,
        )

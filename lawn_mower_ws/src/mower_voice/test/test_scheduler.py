from mower_voice.events import make_event
from mower_voice.scheduler import VoiceScheduler


def test_scheduler_prioritizes_and_preempts():
    scheduler = VoiceScheduler(queue_size=3)
    normal = make_event('mission_started', 'a')
    urgent = make_event('emergency_stop')

    assert scheduler.submit(normal, now=1.0).accepted
    current, _ = scheduler.pop_next(now=1.0)
    assert current == normal
    result = scheduler.submit(urgent, now=2.0)

    assert result.accepted
    assert result.preempt


def test_scheduler_deduplicates_during_cooldown():
    scheduler = VoiceScheduler()
    event = make_event('obstacle_stop')

    assert scheduler.submit(event, now=1.0).accepted
    scheduler.pop_next(now=1.0)
    scheduler.complete_current()

    result = scheduler.submit(event, now=2.0)
    assert not result.accepted
    assert result.reason == 'cooldown'


def test_full_queue_evicts_lower_priority():
    scheduler = VoiceScheduler(queue_size=1)
    normal = make_event('mission_started', 'a')
    urgent = make_event('sensor_stale')

    assert scheduler.submit(normal, now=1.0).accepted
    result = scheduler.submit(urgent, now=2.0)

    assert result.accepted
    assert result.evicted == 1
    selected, _ = scheduler.pop_next(now=2.0)
    assert selected == urgent


def test_expired_event_is_dropped_before_playback():
    scheduler = VoiceScheduler()
    event = make_event('mission_started', 'a')

    scheduler.submit(event, now=1.0)
    selected, expired = scheduler.pop_next(now=100.0)

    assert selected is None
    assert expired == 1

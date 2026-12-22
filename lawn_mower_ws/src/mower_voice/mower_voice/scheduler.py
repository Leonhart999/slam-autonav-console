"""Bounded deterministic priority scheduling for voice events."""

from dataclasses import dataclass
import time


@dataclass(frozen=True)
class Submission:
    accepted: bool
    preempt: bool = False
    reason: str = ''
    evicted: int = 0


class VoiceScheduler:
    """Keep a single playback channel responsive to safety announcements."""

    def __init__(self, queue_size=20):
        if int(queue_size) <= 0:
            raise ValueError('queue_size must be positive')
        self.queue_size = int(queue_size)
        self.pending = []
        self.current = None
        self.last_accepted = {}
        self.sequence = 0

    def submit(self, event, now=None):
        now = time.monotonic() if now is None else float(now)
        last = self.last_accepted.get(event.dedupe_key)
        if last is not None and now - last < event.cooldown_sec:
            return Submission(False, reason='cooldown')
        if self.current and self.current.dedupe_key == event.dedupe_key:
            return Submission(False, reason='already_playing')
        if any(
            item[2].dedupe_key == event.dedupe_key
            for item in self.pending
        ):
            return Submission(False, reason='already_queued')

        evicted = 0
        if len(self.pending) >= self.queue_size:
            lowest = min(
                self.pending,
                key=lambda item: (item[2].priority, -item[0]),
            )
            if event.priority <= lowest[2].priority:
                return Submission(False, reason='queue_full')
            self.pending.remove(lowest)
            evicted = 1

        self.sequence += 1
        self.pending.append((self.sequence, now, event))
        self.last_accepted[event.dedupe_key] = now
        preempt = bool(
            self.current
            and event.interrupt
            and event.priority > self.current.priority
        )
        return Submission(True, preempt=preempt, evicted=evicted)

    def pop_next(self, now=None):
        now = time.monotonic() if now is None else float(now)
        active = []
        expired = 0
        for item in self.pending:
            if now - item[1] > item[2].ttl_sec:
                expired += 1
            else:
                active.append(item)
        self.pending = active
        if not self.pending:
            return None, expired
        selected = max(
            self.pending,
            key=lambda item: (item[2].priority, -item[0]),
        )
        self.pending.remove(selected)
        self.current = selected[2]
        return self.current, expired

    def complete_current(self):
        self.current = None

    def clear(self):
        count = len(self.pending)
        self.pending.clear()
        return count

    @property
    def queue_length(self):
        return len(self.pending)

"""ROS-independent sensor freshness checks used by the safety supervisor."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class FreshnessDecision:
    """Result of evaluating all required safety inputs."""

    safe: bool
    reason: str
    ages: dict


class FreshnessMonitor:
    """Track the last update time for named inputs and enforce timeouts."""

    def __init__(self, timeouts):
        if not timeouts:
            raise ValueError('at least one freshness timeout is required')
        self.timeouts = {}
        self.last_updates = {}
        for name, timeout in timeouts.items():
            timeout = float(timeout)
            if timeout <= 0.0:
                raise ValueError(f'{name} timeout must be greater than zero')
            self.timeouts[str(name)] = timeout

    def update(self, name, timestamp):
        if name not in self.timeouts:
            raise KeyError(name)
        self.last_updates[name] = float(timestamp)

    def age(self, name, timestamp):
        if name not in self.last_updates:
            return math.inf
        age = float(timestamp) - self.last_updates[name]
        return age if age >= 0.0 else math.inf

    def evaluate(self, timestamp, required=None):
        names = list(required) if required is not None else list(self.timeouts)
        ages = {name: self.age(name, timestamp) for name in self.timeouts}
        for name in names:
            if name not in self.timeouts:
                raise KeyError(name)
            if ages[name] > self.timeouts[name]:
                return FreshnessDecision(False, f'{name}_stale', ages)
        return FreshnessDecision(True, 'inputs_fresh', ages)

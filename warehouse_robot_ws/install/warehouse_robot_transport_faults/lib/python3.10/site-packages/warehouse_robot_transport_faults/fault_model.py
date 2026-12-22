"""ROS-independent deterministic transport fault decisions."""

from dataclasses import dataclass
import random


SUPPORTED_TARGETS = ('scan', 'odom', 'battery', 'imu')
SUPPORTED_FAULTS = (
    'delay',
    'jitter',
    'drop',
    'burst_drop',
    'duplicate',
    'reorder',
    'freeze',
    'future_stamp',
    'past_stamp',
    'invalid_value',
)


@dataclass(frozen=True)
class FaultDecision:
    """Decision applied to one incoming message."""

    drop: bool = False
    delay_sec: float = 0.0
    duplicate: bool = False
    stamp_offset_sec: float = 0.0
    invalid_value: bool = False
    freeze: bool = False


class FaultModel:
    """Produce reproducible per-message behavior for one active fault."""

    def __init__(self):
        self.clear()

    def configure(self, target, fault_type, value, seed):
        target = str(target).strip()
        fault_type = str(fault_type).strip()
        value = float(value)
        if target not in SUPPORTED_TARGETS:
            raise ValueError(
                f'unsupported target {target}; allowed: '
                + ', '.join(SUPPORTED_TARGETS)
            )
        if fault_type not in SUPPORTED_FAULTS:
            raise ValueError(
                f'unsupported fault {fault_type}; allowed: '
                + ', '.join(SUPPORTED_FAULTS)
            )
        if value < 0.0:
            raise ValueError('fault value cannot be negative')
        if fault_type == 'drop' and value > 1.0:
            raise ValueError('drop probability must be between 0 and 1')
        self.target = target
        self.fault_type = fault_type
        self.value = value
        self.seed = int(seed)
        self.random = random.Random(self.seed)
        self.active = True
        self.received_count = 0
        self.forwarded_count = 0
        self.dropped_count = 0
        self.duplicated_count = 0

    def clear(self):
        self.target = ''
        self.fault_type = 'none'
        self.value = 0.0
        self.seed = 0
        self.random = random.Random(0)
        self.active = False
        self.received_count = 0
        self.forwarded_count = 0
        self.dropped_count = 0
        self.duplicated_count = 0

    def deactivate(self):
        """Stop modifying messages while retaining the last audit counters."""
        self.active = False

    def decide(self, target):
        if not self.active or target != self.target:
            return FaultDecision()
        self.received_count += 1
        if self.fault_type == 'delay':
            return FaultDecision(delay_sec=self.value)
        if self.fault_type == 'jitter':
            return FaultDecision(
                delay_sec=self.random.uniform(0.0, self.value)
            )
        if self.fault_type == 'drop':
            drop = self.random.random() < self.value
            if drop:
                self.dropped_count += 1
            return FaultDecision(drop=drop)
        if self.fault_type == 'burst_drop':
            self.dropped_count += 1
            return FaultDecision(drop=True)
        if self.fault_type == 'duplicate':
            return FaultDecision(duplicate=True)
        if self.fault_type == 'reorder':
            return FaultDecision(
                delay_sec=self.value if self.received_count % 2 else 0.0
            )
        if self.fault_type == 'freeze':
            return FaultDecision(freeze=True)
        if self.fault_type == 'future_stamp':
            return FaultDecision(stamp_offset_sec=self.value)
        if self.fault_type == 'past_stamp':
            return FaultDecision(stamp_offset_sec=-self.value)
        if self.fault_type == 'invalid_value':
            return FaultDecision(invalid_value=True)
        raise RuntimeError(f'unhandled fault type {self.fault_type}')

    def mark_forwarded(self, count=1):
        self.forwarded_count += int(count)

    def mark_duplicated(self):
        self.duplicated_count += 1

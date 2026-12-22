"""Deterministic warehouse traffic scenarios independent of ROS."""

from dataclasses import dataclass
import math


SUPPORTED_SCENARIOS = (
    'normal_operation',
    'pedestrian_crossing',
    'forklift_crossing',
    'mixed_traffic',
    'aisle_blocked',
    'station_occupied',
)


@dataclass
class DynamicActor:
    """A circular collision footprint moving between two endpoints."""

    name: str
    kind: str
    start_x: float
    start_y: float
    end_x: float
    end_y: float
    speed: float
    radius: float
    x: float = 0.0
    y: float = 0.0
    direction: float = 1.0

    def __post_init__(self):
        if self.speed <= 0.0 or self.radius <= 0.0:
            raise ValueError('actor speed and radius must be positive')
        if math.hypot(
            self.end_x - self.start_x, self.end_y - self.start_y
        ) <= 0.0:
            raise ValueError('actor path must have non-zero length')
        self.reset()

    def reset(self):
        self.x = float(self.start_x)
        self.y = float(self.start_y)
        self.direction = 1.0

    def update(self, dt):
        """Advance along the path and bounce at either endpoint."""
        if dt <= 0.0:
            return
        path_x = self.end_x - self.start_x
        path_y = self.end_y - self.start_y
        path_length = math.hypot(path_x, path_y)
        unit_x = path_x / path_length
        unit_y = path_y / path_length
        progress = (
            (self.x - self.start_x) * unit_x
            + (self.y - self.start_y) * unit_y
        )
        progress += self.direction * self.speed * dt
        while progress > path_length or progress < 0.0:
            if progress > path_length:
                progress = 2.0 * path_length - progress
                self.direction = -1.0
            elif progress < 0.0:
                progress = -progress
                self.direction = 1.0
        self.x = self.start_x + unit_x * progress
        self.y = self.start_y + unit_y * progress

    def update_avoiding(self, dt, robot_x, robot_y, clearance):
        """Advance unless the actor would enter the robot's yielding zone."""
        if clearance <= 0.0:
            raise ValueError('clearance must be positive')
        previous = (self.x, self.y, self.direction)
        self.update(dt)
        if math.hypot(self.x - robot_x, self.y - robot_y) <= (
            self.radius + clearance
        ):
            self.x, self.y, self.direction = previous
            self.direction *= -1.0
            return False
        return True

    @property
    def yaw(self):
        heading = math.atan2(
            self.end_y - self.start_y, self.end_x - self.start_x
        )
        return heading if self.direction > 0.0 else heading + math.pi


def create_scenario_actors(scenario_name):
    """Create freshly reset dynamic actors for a named scenario."""
    if scenario_name not in SUPPORTED_SCENARIOS:
        raise ValueError(f'unsupported scenario: {scenario_name}')

    pedestrian = DynamicActor(
        name='行人',
        kind='pedestrian',
        start_x=0.45,
        start_y=-2.8,
        end_x=0.45,
        end_y=2.8,
        speed=0.42,
        radius=0.18,
    )
    forklift = DynamicActor(
        name='叉车',
        kind='forklift',
        start_x=-3.8,
        start_y=-2.65,
        end_x=3.8,
        end_y=-2.65,
        speed=0.55,
        radius=0.42,
    )

    if scenario_name == 'pedestrian_crossing':
        return [pedestrian]
    if scenario_name == 'forklift_crossing':
        return [forklift]
    if scenario_name == 'mixed_traffic':
        return [pedestrian, forklift]
    return []

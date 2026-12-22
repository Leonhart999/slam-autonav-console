"""ROS-independent proximity fusion and threshold logic."""

from dataclasses import dataclass
import math


DIRECTIONS = ('front', 'rear', 'left', 'right')


@dataclass(frozen=True)
class ProximityDecision:
    state: str
    source: str
    speed_limit: float
    reason: str


class ProximityFusion:
    def __init__(
        self,
        stop_distance,
        slow_distance,
        clear_distance,
        maximum_speed,
    ):
        if not 0.0 < stop_distance < slow_distance < clear_distance:
            raise ValueError(
                'expected stop_distance < slow_distance < clear_distance'
            )
        if maximum_speed <= 0.0:
            raise ValueError('maximum_speed must be positive')
        self.stop_distance = float(stop_distance)
        self.slow_distance = float(slow_distance)
        self.clear_distance = float(clear_distance)
        self.maximum_speed = float(maximum_speed)
        self.previous_state = 'STALE'

    def decide(self, distances, sources, fresh):
        if set(distances) != set(DIRECTIONS):
            raise ValueError('all four directions are required')
        if not fresh:
            self.previous_state = 'STALE'
            return ProximityDecision(
                'STALE', 'sensor_health', 0.0, 'sensor_data_stale'
            )
        finite = {
            name: float(value)
            for name, value in distances.items()
            if math.isfinite(value) and value >= 0.0
        }
        if finite:
            direction = min(finite, key=finite.get)
            nearest = finite[direction]
            source = sources.get(direction, direction)
        else:
            nearest = math.inf
            source = 'none'

        if self.previous_state == 'STOP' and nearest < self.clear_distance:
            state = 'STOP'
        elif nearest <= self.stop_distance:
            state = 'STOP'
        elif nearest <= self.slow_distance:
            state = 'SLOW'
        else:
            state = 'CLEAR'
        self.previous_state = state

        if state == 'STOP':
            speed_limit = 0.0
            reason = 'obstacle_within_stop_distance'
        elif state == 'SLOW':
            span = self.slow_distance - self.stop_distance
            ratio = (nearest - self.stop_distance) / span
            speed_limit = self.maximum_speed * max(0.0, min(1.0, ratio))
            reason = 'obstacle_within_slow_distance'
        else:
            speed_limit = self.maximum_speed
            reason = ''
        return ProximityDecision(state, source, speed_limit, reason)


def sector_minimum(scan, center, half_width):
    """Return the nearest valid scan range in an angular sector."""

    minimum = math.inf
    for index, value in enumerate(scan.ranges):
        angle = scan.angle_min + index * scan.angle_increment
        delta = math.atan2(
            math.sin(angle - center),
            math.cos(angle - center),
        )
        if abs(delta) > half_width:
            continue
        numeric = float(value)
        if math.isnan(numeric) or numeric < scan.range_min:
            continue
        if math.isfinite(numeric) and numeric <= scan.range_max:
            minimum = min(minimum, numeric)
    return minimum

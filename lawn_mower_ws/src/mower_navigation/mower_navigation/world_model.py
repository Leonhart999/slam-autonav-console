"""ROS-independent lawn map and deterministic dynamic obstacles."""

from dataclasses import dataclass, replace
import math


@dataclass(frozen=True)
class Bounds:
    min_x: float
    min_y: float
    max_x: float
    max_y: float

    def __post_init__(self):
        values = (self.min_x, self.min_y, self.max_x, self.max_y)
        if not all(math.isfinite(value) for value in values):
            raise ValueError('bounds must be finite')
        if self.min_x >= self.max_x or self.min_y >= self.max_y:
            raise ValueError('bounds must have positive area')


@dataclass(frozen=True)
class Obstacle:
    obstacle_id: str
    x: float
    y: float
    radius: float
    velocity_x: float = 0.0
    velocity_y: float = 0.0

    def __post_init__(self):
        values = (
            self.x,
            self.y,
            self.radius,
            self.velocity_x,
            self.velocity_y,
        )
        if not self.obstacle_id.strip():
            raise ValueError('obstacle_id cannot be empty')
        if not all(math.isfinite(value) for value in values):
            raise ValueError('obstacle values must be finite')
        if self.radius <= 0.0:
            raise ValueError('obstacle radius must be positive')

    def step(self, seconds, bounds):
        if seconds < 0.0 or not math.isfinite(seconds):
            raise ValueError('step time must be finite and non-negative')
        minimum_x = bounds.min_x + self.radius
        maximum_x = bounds.max_x - self.radius
        minimum_y = bounds.min_y + self.radius
        maximum_y = bounds.max_y - self.radius
        if minimum_x > maximum_x or minimum_y > maximum_y:
            raise ValueError('obstacle does not fit inside bounds')
        x = self.x + self.velocity_x * seconds
        y = self.y + self.velocity_y * seconds
        velocity_x = self.velocity_x
        velocity_y = self.velocity_y
        if x < minimum_x or x > maximum_x:
            x = max(minimum_x, min(maximum_x, x))
            velocity_x = -velocity_x
        if y < minimum_y or y > maximum_y:
            y = max(minimum_y, min(maximum_y, y))
            velocity_y = -velocity_y
        return replace(
            self,
            x=x,
            y=y,
            velocity_x=velocity_x,
            velocity_y=velocity_y,
        )


class ObstacleStore:
    """Maintain a bounded, deterministic set of named obstacles."""

    def __init__(self, bounds, maximum_count=32):
        if maximum_count <= 0:
            raise ValueError('maximum obstacle count must be positive')
        self.bounds = bounds
        self.maximum_count = int(maximum_count)
        self._items = {}

    @property
    def obstacles(self):
        return tuple(self._items[key] for key in sorted(self._items))

    def spawn(self, obstacle):
        if obstacle.obstacle_id in self._items:
            raise ValueError('obstacle_id already exists')
        if len(self._items) >= self.maximum_count:
            raise ValueError('maximum obstacle count reached')
        self._validate_position(obstacle)
        self._items[obstacle.obstacle_id] = obstacle

    def move(self, obstacle):
        if obstacle.obstacle_id not in self._items:
            raise ValueError('unknown obstacle_id')
        self._validate_position(obstacle)
        self._items[obstacle.obstacle_id] = obstacle

    def remove(self, obstacle_id):
        if obstacle_id not in self._items:
            raise ValueError('unknown obstacle_id')
        del self._items[obstacle_id]

    def reset(self):
        count = len(self._items)
        self._items.clear()
        return count

    def step(self, seconds):
        self._items = {
            key: obstacle.step(seconds, self.bounds)
            for key, obstacle in self._items.items()
        }

    def _validate_position(self, obstacle):
        if not (
            self.bounds.min_x + obstacle.radius <= obstacle.x
            <= self.bounds.max_x - obstacle.radius
            and self.bounds.min_y + obstacle.radius <= obstacle.y
            <= self.bounds.max_y - obstacle.radius
        ):
            raise ValueError('obstacle must fit inside lawn bounds')


def build_occupancy_grid(bounds, resolution, exclusions):
    """Build a static lawn map with lethal borders and circular exclusions."""

    if resolution <= 0.0 or not math.isfinite(resolution):
        raise ValueError('map resolution must be positive')
    width = int(math.ceil((bounds.max_x - bounds.min_x) / resolution))
    height = int(math.ceil((bounds.max_y - bounds.min_y) / resolution))
    if width < 3 or height < 3:
        raise ValueError('map must contain at least three cells per side')
    data = []
    for row in range(height):
        y = bounds.min_y + (row + 0.5) * resolution
        for column in range(width):
            x = bounds.min_x + (column + 0.5) * resolution
            border = (
                row == 0
                or column == 0
                or row == height - 1
                or column == width - 1
            )
            excluded = any(
                math.hypot(x - circle[0], y - circle[1]) <= circle[2]
                for circle in exclusions
            )
            data.append(100 if border or excluded else 0)
    return width, height, tuple(data)

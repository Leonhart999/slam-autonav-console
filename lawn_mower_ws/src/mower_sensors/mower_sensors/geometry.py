"""ROS-independent two-dimensional sensor geometry."""

from dataclasses import dataclass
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
class Circle:
    x: float
    y: float
    radius: float

    def __post_init__(self):
        if not all(math.isfinite(value) for value in (
            self.x, self.y, self.radius
        )):
            raise ValueError('circle values must be finite')
        if self.radius <= 0.0:
            raise ValueError('circle radius must be positive')


def ray_circle_distance(origin, angle, circle):
    """Return the first non-negative ray intersection or infinity."""

    direction_x = math.cos(angle)
    direction_y = math.sin(angle)
    offset_x = origin[0] - circle.x
    offset_y = origin[1] - circle.y
    projection = offset_x * direction_x + offset_y * direction_y
    determinant = (
        projection * projection
        - (offset_x * offset_x + offset_y * offset_y - circle.radius ** 2)
    )
    if determinant < 0.0:
        return math.inf
    root = math.sqrt(max(0.0, determinant))
    distances = (
        -projection - root,
        -projection + root,
    )
    valid = [distance for distance in distances if distance >= 0.0]
    return min(valid, default=math.inf)


def ray_bounds_distance(origin, angle, bounds):
    """Return the first intersection with a rectangular lawn boundary."""

    direction_x = math.cos(angle)
    direction_y = math.sin(angle)
    candidates = []
    if abs(direction_x) > 1.0e-12:
        for x in (bounds.min_x, bounds.max_x):
            distance = (x - origin[0]) / direction_x
            y = origin[1] + distance * direction_y
            if distance >= 0.0 and bounds.min_y <= y <= bounds.max_y:
                candidates.append(distance)
    if abs(direction_y) > 1.0e-12:
        for y in (bounds.min_y, bounds.max_y):
            distance = (y - origin[1]) / direction_y
            x = origin[0] + distance * direction_x
            if distance >= 0.0 and bounds.min_x <= x <= bounds.max_x:
                candidates.append(distance)
    return min(candidates, default=math.inf)


def raycast(origin, angle, bounds, circles, minimum, maximum):
    if minimum < 0.0 or maximum <= minimum:
        raise ValueError('invalid sensor range')
    distance = ray_bounds_distance(origin, angle, bounds)
    for circle in circles:
        distance = min(distance, ray_circle_distance(origin, angle, circle))
    if distance < minimum:
        return minimum
    if distance > maximum:
        return math.inf
    return distance


def scan_ranges(
    origin,
    yaw,
    bounds,
    circles,
    angle_min,
    angle_max,
    angle_increment,
    range_min,
    range_max,
):
    if angle_increment <= 0.0 or angle_max < angle_min:
        raise ValueError('invalid scan angles')
    count = int(round((angle_max - angle_min) / angle_increment)) + 1
    return tuple(
        raycast(
            origin,
            yaw + angle_min + index * angle_increment,
            bounds,
            circles,
            range_min,
            range_max,
        )
        for index in range(count)
    )


def cone_distance(
    origin,
    yaw,
    field_of_view,
    samples,
    bounds,
    circles,
    range_min,
    range_max,
):
    if not 0.0 < field_of_view <= math.pi or samples < 1:
        raise ValueError('invalid ultrasonic cone')
    if samples == 1:
        angles = (yaw,)
    else:
        step = field_of_view / (samples - 1)
        angles = tuple(
            yaw - field_of_view / 2.0 + index * step
            for index in range(samples)
        )
    return min(
        raycast(
            origin,
            angle,
            bounds,
            circles,
            range_min,
            range_max,
        )
        for angle in angles
    )

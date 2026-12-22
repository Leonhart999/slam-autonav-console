"""Pure geometry helpers for deterministic sensor simulation."""

import math


def ray_circle_distance(origin_x, origin_y, angle, center_x, center_y, radius):
    """Return the first forward intersection distance or None."""
    obstacle_dx = center_x - origin_x
    obstacle_dy = center_y - origin_y
    direction_x = math.cos(angle)
    direction_y = math.sin(angle)
    projection = obstacle_dx * direction_x + obstacle_dy * direction_y
    if projection <= 0.0:
        return None
    perpendicular_squared = (
        obstacle_dx ** 2 + obstacle_dy ** 2 - projection ** 2
    )
    radius_squared = radius ** 2
    if perpendicular_squared > radius_squared:
        return None
    return projection - math.sqrt(
        max(radius_squared - perpendicular_squared, 0.0)
    )


def ray_occupancy_distance(
    origin_x,
    origin_y,
    angle,
    map_origin_x,
    map_origin_y,
    resolution,
    width,
    height,
    data,
    range_min,
    range_max,
    occupied_threshold=50,
):
    """Return the first occupied-grid hit along a ray or ``None``.

    Leaving the known map is treated as a hit so the synthetic laser also
    represents the warehouse boundary when a map does not contain an explicit
    occupied border cell at every sampled angle.
    """
    if resolution <= 0.0 or width <= 0 or height <= 0:
        raise ValueError('occupancy grid dimensions must be positive')
    if len(data) != width * height:
        raise ValueError('occupancy grid data length does not match dimensions')
    if range_min < 0.0 or range_max <= range_min:
        raise ValueError('laser ranges are invalid')

    direction_x = math.cos(angle)
    direction_y = math.sin(angle)
    step = max(resolution * 0.5, 0.01)
    distance = max(range_min, step)
    while distance <= range_max:
        x = origin_x + direction_x * distance
        y = origin_y + direction_y * distance
        column = math.floor((x - map_origin_x) / resolution)
        row = math.floor((y - map_origin_y) / resolution)
        if column < 0 or column >= width or row < 0 or row >= height:
            return distance
        value = int(data[row * width + column])
        if value < 0 or value >= occupied_threshold:
            return distance
        distance += step
    return None

"""ROS-independent warehouse occupancy-grid goal validation."""

import math


def pose_has_clearance(
    x,
    y,
    map_origin_x,
    map_origin_y,
    resolution,
    width,
    height,
    data,
    clearance_radius=0.22,
    occupied_threshold=50,
):
    """Return whether a circular robot pose is inside known free map space."""
    if resolution <= 0.0 or width <= 0 or height <= 0:
        raise ValueError('occupancy grid dimensions must be positive')
    if len(data) != width * height:
        raise ValueError('occupancy grid data length does not match dimensions')
    if clearance_radius < 0.0:
        raise ValueError('clearance radius cannot be negative')

    target_column = math.floor((x - map_origin_x) / resolution)
    target_row = math.floor((y - map_origin_y) / resolution)
    if (
        target_column < 0
        or target_column >= width
        or target_row < 0
        or target_row >= height
    ):
        return False

    minimum_column = math.floor(
        (x - clearance_radius - map_origin_x) / resolution
    )
    maximum_column = math.floor(
        (x + clearance_radius - map_origin_x) / resolution
    )
    minimum_row = math.floor(
        (y - clearance_radius - map_origin_y) / resolution
    )
    maximum_row = math.floor(
        (y + clearance_radius - map_origin_y) / resolution
    )
    if (
        minimum_column < 0
        or maximum_column >= width
        or minimum_row < 0
        or maximum_row >= height
    ):
        return False

    radius_squared = clearance_radius ** 2
    for row in range(minimum_row, maximum_row + 1):
        cell_min_y = map_origin_y + row * resolution
        cell_max_y = cell_min_y + resolution
        nearest_y = min(max(y, cell_min_y), cell_max_y)
        for column in range(minimum_column, maximum_column + 1):
            cell_min_x = map_origin_x + column * resolution
            cell_max_x = cell_min_x + resolution
            nearest_x = min(max(x, cell_min_x), cell_max_x)
            if (
                (nearest_x - x) ** 2 + (nearest_y - y) ** 2
                > radius_squared
            ):
                continue
            value = int(data[row * width + column])
            if value < 0 or value >= occupied_threshold:
                return False
    return True

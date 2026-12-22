"""Geometry shared by the RViz warehouse map and its unit tests."""

from dataclasses import dataclass
import math


PRODUCT_BRAND = '凡猫测试学院'
PRODUCT_NAME = '仓储移动机器人测试实训平台'


@dataclass(frozen=True)
class Rectangle:
    """An axis-aligned rectangle expressed by center and full size."""

    x: float
    y: float
    width: float
    height: float


MAP_ORIGIN_X = -6.0
MAP_ORIGIN_Y = -4.0
MAP_WIDTH_METERS = 12.0
MAP_HEIGHT_METERS = 8.0
MAP_RESOLUTION = 0.05

SHELVES = (
    Rectangle(-2.35, -1.90, 3.10, 0.55),
    Rectangle(2.35, -1.90, 3.10, 0.55),
    Rectangle(-2.35, 0.00, 3.10, 0.55),
    Rectangle(2.35, 0.00, 3.10, 0.55),
    Rectangle(-2.35, 1.90, 3.10, 0.55),
    Rectangle(2.35, 1.90, 3.10, 0.55),
)

STATIONS = {
    '充电区 C01': (-5.0, -3.1),
    '收货区 R01': (-4.8, 3.1),
    '拣选位 P01': (-4.7, 0.95),
    '发货区 S01': (4.8, 3.1),
    '缓存区 B01': (4.8, -3.1),
}

DEFAULT_MISSION = {
    'pickup': (*STATIONS['拣选位 P01'], 0.0),
    'dropoff': (*STATIONS['发货区 S01'], math.pi),
    'charger': (*STATIONS['充电区 C01'], 0.0),
}

MISSION_PRESETS = {
    'cross_zone': DEFAULT_MISSION,
    'receiving_to_buffer': {
        'pickup': (*STATIONS['收货区 R01'], 0.0),
        'dropoff': (*STATIONS['缓存区 B01'], math.pi),
        'charger': (*STATIONS['充电区 C01'], 0.0),
    },
    'aisle_transfer': {
        'pickup': (-4.7, -0.95, 0.0),
        'dropoff': (4.7, 0.95, math.pi),
        'charger': (*STATIONS['充电区 C01'], 0.0),
    },
}

SCENARIO_LABELS = {
    'normal_operation': '正常班次',
    'pedestrian_crossing': '人员横穿',
    'forklift_crossing': '叉车穿行',
    'mixed_traffic': '人车混行',
    'aisle_blocked': '巷道封锁',
    'station_occupied': '发货站占用',
}

SCENARIO_STATIC_OBSTACLES = {
    'aisle_blocked': (
        Rectangle(-2.35, 0.95, 0.60, 1.05),
    ),
    'station_occupied': (
        Rectangle(4.8, 3.1, 0.80, 0.80),
    ),
}


def grid_size():
    """Return the integer occupancy-grid dimensions."""
    return (
        int(round(MAP_WIDTH_METERS / MAP_RESOLUTION)),
        int(round(MAP_HEIGHT_METERS / MAP_RESOLUTION)),
    )


def world_to_cell(x, y):
    """Convert a world point to a grid cell or return None when outside."""
    column = math.floor((x - MAP_ORIGIN_X) / MAP_RESOLUTION)
    row = math.floor((y - MAP_ORIGIN_Y) / MAP_RESOLUTION)
    width, height = grid_size()
    if column < 0 or column >= width or row < 0 or row >= height:
        return None
    return column, row


def point_in_rectangle(x, y, rectangle, padding=0.0):
    """Return whether a point lies inside a padded rectangle."""
    return (
        abs(x - rectangle.x) <= rectangle.width / 2.0 + padding
        and abs(y - rectangle.y) <= rectangle.height / 2.0 + padding
    )


def scenario_obstacles(scenario_name):
    """Return static occupancy additions for a named scenario."""
    return SCENARIO_STATIC_OBSTACLES.get(scenario_name, ())


def build_occupancy_data(
    wall_thickness=0.08, scenario_name='normal_operation'
):
    """Build a deterministic warehouse occupancy grid for a scenario."""
    width, height = grid_size()
    values = [0] * (width * height)
    maximum_x = MAP_ORIGIN_X + MAP_WIDTH_METERS
    maximum_y = MAP_ORIGIN_Y + MAP_HEIGHT_METERS
    obstacles = SHELVES + tuple(scenario_obstacles(scenario_name))

    for row in range(height):
        y = MAP_ORIGIN_Y + (row + 0.5) * MAP_RESOLUTION
        for column in range(width):
            x = MAP_ORIGIN_X + (column + 0.5) * MAP_RESOLUTION
            is_wall = (
                x <= MAP_ORIGIN_X + wall_thickness
                or x >= maximum_x - wall_thickness
                or y <= MAP_ORIGIN_Y + wall_thickness
                or y >= maximum_y - wall_thickness
            )
            is_obstacle = any(
                point_in_rectangle(x, y, obstacle)
                for obstacle in obstacles
            )
            if is_wall or is_obstacle:
                values[row * width + column] = 100
    return values

"""Pure geometry for deterministic rectangular coverage planning."""

from dataclasses import dataclass
import heapq
import math


_EPSILON = 1.0e-9


@dataclass(frozen=True)
class Point2D:
    """A two-dimensional path point."""

    x: float
    y: float
    yaw: float


@dataclass(frozen=True)
class CoveragePlan:
    """A coverage path and its summary values."""

    points: tuple[Point2D, ...]
    lane_count: int
    estimated_distance: float


@dataclass(frozen=True)
class CircleExclusion:
    """A circular no-go area in map coordinates."""

    x: float
    y: float
    radius: float

    def __post_init__(self):
        if not all(math.isfinite(value) for value in (
            self.x, self.y, self.radius
        )):
            raise ValueError('exclusion values must be finite')
        if self.radius <= 0.0:
            raise ValueError('exclusion radius must be positive')


@dataclass(frozen=True)
class CoverageSegment:
    """A straight segment on which the cutting blade may run."""

    start: Point2D
    end: Point2D
    lane_index: int


def _clip_line_to_rectangle(
    offset: float,
    direction_x: float,
    direction_y: float,
    normal_x: float,
    normal_y: float,
    min_x: float,
    min_y: float,
    max_x: float,
    max_y: float,
):
    """Return the interval on a directed line that lies in a rectangle."""
    low = -math.inf
    high = math.inf
    origin_x = normal_x * offset
    origin_y = normal_y * offset

    for origin, direction, lower, upper in (
        (origin_x, direction_x, min_x, max_x),
        (origin_y, direction_y, min_y, max_y),
    ):
        if abs(direction) < _EPSILON:
            if origin < lower - _EPSILON or origin > upper + _EPSILON:
                return None
            continue
        first = (lower - origin) / direction
        second = (upper - origin) / direction
        low = max(low, min(first, second))
        high = min(high, max(first, second))
        if low > high:
            return None
    return low, high


def _lane_offsets(
    minimum: float,
    maximum: float,
    width: float,
    spacing: float,
):
    usable_span = maximum - minimum
    if usable_span < width - _EPSILON:
        return [(minimum + maximum) / 2.0]
    first = minimum + width / 2.0
    last = maximum - width / 2.0
    offsets = []
    value = first
    while value <= last + _EPSILON:
        offsets.append(min(value, last))
        value += spacing
    if last - offsets[-1] > _EPSILON:
        offsets.append(last)
    return offsets


def plan_rectangle(
    min_x: float,
    min_y: float,
    max_x: float,
    max_y: float,
    cutting_width: float,
    overlap_ratio: float = 0.1,
    safety_margin: float = 0.0,
    sweep_angle: float = 0.0,
) -> CoveragePlan:
    """Create a boustrophedon path clipped to an axis-aligned rectangle."""
    values = (
        min_x,
        min_y,
        max_x,
        max_y,
        cutting_width,
        overlap_ratio,
        safety_margin,
        sweep_angle,
    )
    if not all(math.isfinite(value) for value in values):
        raise ValueError('coverage parameters must be finite')
    if max_x <= min_x or max_y <= min_y:
        raise ValueError('rectangle bounds must have positive area')
    if cutting_width <= 0.0:
        raise ValueError('cutting_width must be greater than zero')
    if not 0.0 <= overlap_ratio < 1.0:
        raise ValueError('overlap_ratio must be in [0, 1)')
    if safety_margin < 0.0:
        raise ValueError('safety_margin cannot be negative')

    inner_min_x = min_x + safety_margin
    inner_min_y = min_y + safety_margin
    inner_max_x = max_x - safety_margin
    inner_max_y = max_y - safety_margin
    if inner_max_x <= inner_min_x or inner_max_y <= inner_min_y:
        raise ValueError('safety_margin leaves no traversable area')

    angle = math.atan2(math.sin(sweep_angle), math.cos(sweep_angle))
    direction_x = math.cos(angle)
    direction_y = math.sin(angle)
    normal_x = -direction_y
    normal_y = direction_x
    corners = (
        (inner_min_x, inner_min_y),
        (inner_min_x, inner_max_y),
        (inner_max_x, inner_min_y),
        (inner_max_x, inner_max_y),
    )
    projections = [x * normal_x + y * normal_y for x, y in corners]
    spacing = cutting_width * (1.0 - overlap_ratio)
    offsets = _lane_offsets(
        min(projections), max(projections), cutting_width, spacing
    )

    points = []
    for lane_index, offset in enumerate(offsets):
        clipped = _clip_line_to_rectangle(
            offset,
            direction_x,
            direction_y,
            normal_x,
            normal_y,
            inner_min_x,
            inner_min_y,
            inner_max_x,
            inner_max_y,
        )
        if clipped is None:
            continue
        low, high = clipped
        if lane_index % 2:
            low, high = high, low
        yaw = angle if high >= low else angle + math.pi
        for distance in (low, high):
            points.append(Point2D(
                x=normal_x * offset + direction_x * distance,
                y=normal_y * offset + direction_y * distance,
                yaw=math.atan2(math.sin(yaw), math.cos(yaw)),
            ))

    if not points:
        raise ValueError('no coverage lanes intersect the work area')
    estimated_distance = sum(
        math.hypot(second.x - first.x, second.y - first.y)
        for first, second in zip(points, points[1:])
    )
    return CoveragePlan(tuple(points), len(points) // 2, estimated_distance)


def plan_coverage_segments(
    min_x,
    min_y,
    max_x,
    max_y,
    cutting_width,
    overlap_ratio=0.1,
    safety_margin=0.0,
    exclusions=(),
    exclusion_clearance=0.0,
):
    """Split horizontal coverage lanes around circular exclusions."""
    if exclusion_clearance < 0.0:
        raise ValueError('exclusion_clearance cannot be negative')
    base = plan_rectangle(
        min_x,
        min_y,
        max_x,
        max_y,
        cutting_width,
        overlap_ratio,
        safety_margin,
        0.0,
    )
    planned = []
    for lane_index in range(base.lane_count):
        lane_start = base.points[lane_index * 2]
        lane_end = base.points[lane_index * 2 + 1]
        lower_x = min(lane_start.x, lane_end.x)
        upper_x = max(lane_start.x, lane_end.x)
        intervals = [(lower_x, upper_x)]
        for exclusion in exclusions:
            inflated = exclusion.radius + exclusion_clearance
            delta_y = abs(lane_start.y - exclusion.y)
            if delta_y >= inflated:
                continue
            half_chord = math.sqrt(inflated ** 2 - delta_y ** 2)
            blocked_start = exclusion.x - half_chord
            blocked_end = exclusion.x + half_chord
            remaining = []
            for interval_start, interval_end in intervals:
                if (
                    blocked_end <= interval_start
                    or blocked_start >= interval_end
                ):
                    remaining.append((interval_start, interval_end))
                    continue
                if blocked_start - interval_start > _EPSILON:
                    remaining.append((interval_start, blocked_start))
                if interval_end - blocked_end > _EPSILON:
                    remaining.append((blocked_end, interval_end))
            intervals = remaining
        forward = lane_end.x >= lane_start.x
        if not forward:
            intervals.reverse()
        yaw = 0.0 if forward else math.pi
        for interval_start, interval_end in intervals:
            start_x = interval_start if forward else interval_end
            end_x = interval_end if forward else interval_start
            if abs(end_x - start_x) < cutting_width * 0.25:
                continue
            planned.append(CoverageSegment(
                Point2D(start_x, lane_start.y, yaw),
                Point2D(end_x, lane_start.y, yaw),
                lane_index,
            ))
    if not planned:
        raise ValueError('exclusions leave no mowable coverage segments')
    return tuple(planned)


def plan_grid_path(
    start,
    goal,
    bounds,
    exclusions=(),
    clearance=0.0,
    resolution=0.2,
):
    """Plan a deterministic eight-connected path around static circles."""
    min_x, min_y, max_x, max_y = bounds
    if max_x <= min_x or max_y <= min_y:
        raise ValueError('path bounds must have positive area')
    if resolution <= 0.0 or clearance < 0.0:
        raise ValueError(
            'resolution must be positive and clearance nonnegative'
        )
    width = int(round((max_x - min_x) / resolution)) + 1
    height = int(round((max_y - min_y) / resolution)) + 1

    def to_cell(point):
        return (
            int(round((point[0] - min_x) / resolution)),
            int(round((point[1] - min_y) / resolution)),
        )

    def to_world(cell):
        return (
            min_x + cell[0] * resolution,
            min_y + cell[1] * resolution,
        )

    def valid(cell):
        column, row = cell
        if not 0 <= column < width or not 0 <= row < height:
            return False
        x, y = to_world(cell)
        return all(
            math.hypot(x - item.x, y - item.y)
            >= item.radius + clearance - _EPSILON
            for item in exclusions
        )

    def point_valid(point):
        return (
            min_x - _EPSILON <= point[0] <= max_x + _EPSILON
            and min_y - _EPSILON <= point[1] <= max_y + _EPSILON
            and all(
                math.hypot(point[0] - item.x, point[1] - item.y)
                >= item.radius + clearance - _EPSILON
                for item in exclusions
            )
        )

    def nearest_valid_cell(point):
        center = to_cell(point)
        if valid(center):
            return center
        candidates = []
        for radius in range(1, 6):
            for delta_x in range(-radius, radius + 1):
                for delta_y in range(-radius, radius + 1):
                    candidate = (center[0] + delta_x, center[1] + delta_y)
                    if valid(candidate):
                        world = to_world(candidate)
                        candidates.append((
                            math.hypot(
                                world[0] - point[0], world[1] - point[1]
                            ),
                            candidate,
                        ))
            if candidates:
                return min(candidates)[1]
        raise ValueError('no safe grid cell exists near path endpoint')

    if not point_valid(start) or not point_valid(goal):
        raise ValueError('path endpoint is outside the safe free space')
    start_cell = nearest_valid_cell(start)
    goal_cell = nearest_valid_cell(goal)
    frontier = [(0.0, start_cell)]
    parents = {start_cell: None}
    costs = {start_cell: 0.0}
    moves = (
        (-1, 0, 1.0),
        (0, -1, 1.0),
        (0, 1, 1.0),
        (1, 0, 1.0),
        (-1, -1, math.sqrt(2.0)),
        (-1, 1, math.sqrt(2.0)),
        (1, -1, math.sqrt(2.0)),
        (1, 1, math.sqrt(2.0)),
    )
    while frontier:
        _, current = heapq.heappop(frontier)
        if current == goal_cell:
            break
        for delta_x, delta_y, move_cost in moves:
            neighbor = (current[0] + delta_x, current[1] + delta_y)
            if not valid(neighbor):
                continue
            new_cost = costs[current] + move_cost
            if new_cost >= costs.get(neighbor, math.inf):
                continue
            costs[neighbor] = new_cost
            parents[neighbor] = current
            heuristic = math.hypot(
                goal_cell[0] - neighbor[0], goal_cell[1] - neighbor[1]
            )
            heapq.heappush(frontier, (new_cost + heuristic, neighbor))
    if goal_cell not in parents:
        raise ValueError('no safe transition path exists')

    cells = []
    current = goal_cell
    while current is not None:
        cells.append(current)
        current = parents[current]
    cells.reverse()
    compressed = [cells[0]]
    previous_direction = None
    for first, second in zip(cells, cells[1:]):
        direction = (second[0] - first[0], second[1] - first[1])
        if previous_direction is not None and direction != previous_direction:
            compressed.append(first)
        previous_direction = direction
    compressed.append(cells[-1])

    world_points = [start]
    world_points.extend(to_world(cell) for cell in compressed[1:-1])
    world_points.append(goal)
    result = []
    for index, point in enumerate(world_points):
        if index + 1 < len(world_points):
            next_point = world_points[index + 1]
            yaw = math.atan2(
                next_point[1] - point[1], next_point[0] - point[0]
            )
        elif result:
            yaw = result[-1].yaw
        else:
            yaw = 0.0
        result.append(Point2D(point[0], point[1], yaw))
    return tuple(result)

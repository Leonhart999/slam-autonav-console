"""Pure layout helpers for lawn visualization."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class LawnBounds:
    """Axis-aligned lawn bounds."""

    min_x: float
    min_y: float
    max_x: float
    max_y: float

    def __post_init__(self):
        values = (self.min_x, self.min_y, self.max_x, self.max_y)
        if not all(math.isfinite(value) for value in values):
            raise ValueError('lawn bounds must be finite')
        if self.max_x <= self.min_x or self.max_y <= self.min_y:
            raise ValueError('lawn bounds must have positive area')

    @property
    def width(self):
        return self.max_x - self.min_x

    @property
    def height(self):
        return self.max_y - self.min_y

    @property
    def center(self):
        return (
            (self.min_x + self.max_x) / 2.0,
            (self.min_y + self.max_y) / 2.0,
        )

    def outline(self):
        """Return a closed sequence of boundary coordinates."""
        return (
            (self.min_x, self.min_y),
            (self.max_x, self.min_y),
            (self.max_x, self.max_y),
            (self.min_x, self.max_y),
            (self.min_x, self.min_y),
        )

    def contains(self, x, y):
        return self.min_x <= x <= self.max_x and self.min_y <= y <= self.max_y


def covered_cell_centers(
    data,
    width,
    height,
    resolution,
    origin_x,
    origin_y,
    threshold=50,
):
    """Return world coordinates for covered occupancy-grid cells."""
    if width <= 0 or height <= 0 or resolution <= 0.0:
        raise ValueError('grid dimensions and resolution must be positive')
    if len(data) != width * height:
        raise ValueError('grid data length does not match its dimensions')
    points = []
    for index, value in enumerate(data):
        if value < threshold:
            continue
        row, column = divmod(index, width)
        points.append((
            origin_x + (column + 0.5) * resolution,
            origin_y + (row + 0.5) * resolution,
        ))
    return tuple(points)


def circle_exclusions(xs, ys, radii):
    """Validate parallel exclusion arrays and return coordinate triples."""
    xs = tuple(float(value) for value in xs)
    ys = tuple(float(value) for value in ys)
    radii = tuple(float(value) for value in radii)
    if not xs or len(xs) != len(ys) or len(xs) != len(radii):
        raise ValueError('exclusion arrays must have the same non-zero length')
    if any(
        not all(math.isfinite(value) for value in item)
        or item[2] <= 0.0
        for item in zip(xs, ys, radii)
    ):
        raise ValueError('exclusions must be finite with positive radii')
    return tuple(zip(xs, ys, radii))

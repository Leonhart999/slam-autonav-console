"""ROS-independent motion and coverage models."""

from dataclasses import dataclass
import math


def energy_fraction(power_w, duration_sec, voltage, capacity_ah):
    """Convert an electrical load into a fraction of battery capacity."""
    values = (power_w, duration_sec, voltage, capacity_ah)
    if not all(math.isfinite(value) for value in values):
        raise ValueError('energy inputs must be finite')
    if power_w < 0.0 or duration_sec < 0.0:
        raise ValueError('power and duration cannot be negative')
    if voltage <= 0.0 or capacity_ah <= 0.0:
        raise ValueError('battery voltage and capacity must be positive')
    return power_w * duration_sec / (voltage * capacity_ah * 3600.0)


@dataclass
class MowerState:
    """Planar mower state used by the deterministic simulator."""

    x: float = 0.0
    y: float = 0.0
    yaw: float = 0.0
    linear_velocity: float = 0.0
    angular_velocity: float = 0.0


class DifferentialDriveModel:
    """Integrate planar velocity commands with a fixed-step model."""

    def __init__(self, state=None):
        self.state = state or MowerState()

    def step(self, linear_velocity, angular_velocity, dt):
        if not all(math.isfinite(value) for value in (
            linear_velocity, angular_velocity, dt
        )):
            raise ValueError('motion inputs must be finite')
        if dt < 0.0:
            raise ValueError('dt cannot be negative')
        self.state.linear_velocity = float(linear_velocity)
        self.state.angular_velocity = float(angular_velocity)
        self.state.x += linear_velocity * math.cos(self.state.yaw) * dt
        self.state.y += linear_velocity * math.sin(self.state.yaw) * dt
        self.state.yaw = math.atan2(
            math.sin(self.state.yaw + angular_velocity * dt),
            math.cos(self.state.yaw + angular_velocity * dt),
        )
        return self.state


class CoverageGrid:
    """Track the binary union of areas swept by the cutting disc."""

    def __init__(
        self,
        min_x,
        min_y,
        max_x,
        max_y,
        resolution,
        exclusions=(),
        mowable_margin=0.0,
    ):
        if max_x <= min_x or max_y <= min_y:
            raise ValueError('coverage bounds must have positive area')
        if not math.isfinite(resolution) or resolution <= 0.0:
            raise ValueError('resolution must be greater than zero')
        if mowable_margin < 0.0:
            raise ValueError('mowable_margin cannot be negative')
        if 2.0 * mowable_margin >= min(max_x - min_x, max_y - min_y):
            raise ValueError('mowable_margin leaves no mowable area')
        self.min_x = float(min_x)
        self.min_y = float(min_y)
        self.max_x = float(max_x)
        self.max_y = float(max_y)
        self.resolution = float(resolution)
        self.width = int(math.ceil((max_x - min_x) / resolution))
        self.height = int(math.ceil((max_y - min_y) / resolution))
        self.exclusions = tuple(exclusions)
        self.data = []
        for row in range(self.height):
            y = self.min_y + (row + 0.5) * self.resolution
            for column in range(self.width):
                x = self.min_x + (column + 0.5) * self.resolution
                outside_mowable_area = not (
                    min_x + mowable_margin <= x <= max_x - mowable_margin
                    and min_y + mowable_margin <= y <= max_y - mowable_margin
                )
                excluded = outside_mowable_area or any(
                    math.hypot(x - item[0], y - item[1]) < item[2]
                    for item in self.exclusions
                )
                self.data.append(-1 if excluded else 0)
        self._initial_data = tuple(self.data)
        self._last_pass = [-1] * len(self.data)
        self._visit_count = [0] * len(self.data)
        self.mowable_cells = sum(value == 0 for value in self.data)
        self.excluded_cells = len(self.data) - self.mowable_cells
        self.covered_cells = 0
        self.repeated_cells = 0

    @property
    def total_cells(self):
        return self.mowable_cells

    @property
    def coverage_ratio(self):
        if not self.mowable_cells:
            return 0.0
        return self.covered_cells / self.mowable_cells

    @property
    def repeated_coverage_ratio(self):
        if not self.mowable_cells:
            return 0.0
        return self.repeated_cells / self.mowable_cells

    def reset(self):
        self.data[:] = self._initial_data
        self._last_pass[:] = [-1] * len(self.data)
        self._visit_count[:] = [0] * len(self.data)
        self.covered_cells = 0
        self.repeated_cells = 0

    def mark_disc(self, center_x, center_y, radius, pass_id=0):
        """Mark cells whose centers fall inside a cutting disc."""
        if not all(math.isfinite(value) for value in (
            center_x, center_y, radius
        )):
            raise ValueError('coverage inputs must be finite')
        if radius <= 0.0:
            raise ValueError('cutting radius must be greater than zero')
        minimum_x = (center_x - radius - self.min_x) / self.resolution
        maximum_x = (center_x + radius - self.min_x) / self.resolution
        minimum_y = (center_y - radius - self.min_y) / self.resolution
        maximum_y = (center_y + radius - self.min_y) / self.resolution
        min_column = max(
            0,
            int(math.floor(minimum_x)),
        )
        max_column = min(
            self.width - 1,
            int(math.floor(maximum_x)),
        )
        min_row = max(
            0,
            int(math.floor(minimum_y)),
        )
        max_row = min(
            self.height - 1,
            int(math.floor(maximum_y)),
        )
        newly_covered = 0
        for row in range(min_row, max_row + 1):
            cell_y = self.min_y + (row + 0.5) * self.resolution
            for column in range(min_column, max_column + 1):
                cell_x = self.min_x + (column + 0.5) * self.resolution
                if math.hypot(cell_x - center_x, cell_y - center_y) > radius:
                    continue
                index = row * self.width + column
                if self.data[index] < 0:
                    continue
                if self.data[index] == 0:
                    self.data[index] = 100
                    self.covered_cells += 1
                    newly_covered += 1
                    self._visit_count[index] = 1
                    self._last_pass[index] = pass_id
                elif self._last_pass[index] != pass_id:
                    self._last_pass[index] = pass_id
                    self._visit_count[index] += 1
                    if self._visit_count[index] == 2:
                        self.repeated_cells += 1
        return newly_covered

import math

import pytest

from mower_simulation.model import (
    CoverageGrid,
    DifferentialDriveModel,
    energy_fraction,
)


def test_energy_fraction_uses_voltage_and_amp_hours():
    assert energy_fraction(200.0, 3600.0, 20.0, 10.0) == pytest.approx(1.0)


@pytest.mark.parametrize('values', [
    (-1.0, 1.0, 20.0, 10.0),
    (1.0, -1.0, 20.0, 10.0),
    (1.0, 1.0, 0.0, 10.0),
    (1.0, 1.0, 20.0, 0.0),
])
def test_energy_fraction_rejects_invalid_inputs(values):
    with pytest.raises(ValueError):
        energy_fraction(*values)


def test_differential_drive_integrates_forward_motion():
    model = DifferentialDriveModel()

    state = model.step(0.5, 0.0, 2.0)

    assert state.x == pytest.approx(1.0)
    assert state.y == pytest.approx(0.0)
    assert state.yaw == pytest.approx(0.0)


def test_differential_drive_normalizes_heading():
    model = DifferentialDriveModel()

    state = model.step(0.0, math.pi, 2.0)

    assert -math.pi <= state.yaw <= math.pi


def test_coverage_grid_marks_only_new_cells():
    grid = CoverageGrid(-1.0, -1.0, 1.0, 1.0, 0.1)

    first_count = grid.mark_disc(0.0, 0.0, 0.25)
    second_count = grid.mark_disc(0.0, 0.0, 0.25)

    assert first_count > 0
    assert second_count == 0
    assert grid.covered_cells == first_count
    assert 0.0 < grid.coverage_ratio < 1.0


def test_coverage_grid_reset_clears_progress():
    grid = CoverageGrid(0.0, 0.0, 1.0, 1.0, 0.1)
    grid.mark_disc(0.5, 0.5, 0.2)

    grid.reset()

    assert grid.covered_cells == 0
    assert grid.coverage_ratio == 0.0
    assert set(grid.data) == {0}


def test_exclusion_cells_are_not_counted_as_mowable():
    grid = CoverageGrid(
        -1.0,
        -1.0,
        1.0,
        1.0,
        0.1,
        exclusions=((0.0, 0.0, 0.4),),
    )

    grid.mark_disc(0.0, 0.0, 0.8, pass_id=1)

    assert grid.excluded_cells > 0
    assert grid.total_cells + grid.excluded_cells == len(grid.data)
    assert all(
        value == -1
        for index, value in enumerate(grid.data)
        if grid._initial_data[index] == -1
    )


def test_repeated_coverage_counts_distinct_cutting_passes_only():
    grid = CoverageGrid(-1.0, -1.0, 1.0, 1.0, 0.1)

    grid.mark_disc(0.0, 0.0, 0.3, pass_id=1)
    grid.mark_disc(0.0, 0.0, 0.3, pass_id=1)
    assert grid.repeated_cells == 0

    grid.mark_disc(0.0, 0.0, 0.3, pass_id=2)

    assert grid.repeated_cells > 0
    assert grid.repeated_coverage_ratio > 0.0

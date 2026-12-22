import pytest

from mower_visualization.layout import (
    LawnBounds,
    circle_exclusions,
    covered_cell_centers,
)


def test_lawn_bounds_expose_size_and_center():
    bounds = LawnBounds(-4.0, -3.0, 4.0, 3.0)

    assert bounds.width == pytest.approx(8.0)
    assert bounds.height == pytest.approx(6.0)
    assert bounds.center == pytest.approx((0.0, 0.0))


def test_outline_is_closed_and_contains_five_points():
    bounds = LawnBounds(0.0, 1.0, 2.0, 3.0)

    outline = bounds.outline()

    assert len(outline) == 5
    assert outline[0] == outline[-1]
    assert bounds.contains(1.0, 2.0)
    assert not bounds.contains(3.0, 2.0)


@pytest.mark.parametrize(
    'values',
    [
        (0.0, 0.0, 0.0, 1.0),
        (0.0, 0.0, 1.0, 0.0),
        (0.0, 0.0, float('nan'), 1.0),
    ],
)
def test_invalid_bounds_are_rejected(values):
    with pytest.raises(ValueError):
        LawnBounds(*values)


def test_covered_cell_centers_convert_grid_indices_to_world_coordinates():
    points = covered_cell_centers(
        [0, 100, 60, 0],
        width=2,
        height=2,
        resolution=0.5,
        origin_x=-1.0,
        origin_y=-2.0,
    )

    assert points == ((-0.25, -1.75), (-0.75, -1.25))


def test_covered_cell_centers_reject_invalid_data_length():
    with pytest.raises(ValueError):
        covered_cell_centers([0], 2, 2, 0.1, 0.0, 0.0)


def test_circle_exclusions_accept_parallel_arrays():
    exclusions = circle_exclusions(
        [1.0, -1.0],
        [0.5, -0.5],
        [0.3, 0.2],
    )

    assert exclusions == ((1.0, 0.5, 0.3), (-1.0, -0.5, 0.2))


@pytest.mark.parametrize(
    'values',
    [
        ([], [], []),
        ([0.0], [0.0, 1.0], [0.2]),
        ([0.0], [0.0], [-0.2]),
    ],
)
def test_circle_exclusions_reject_invalid_arrays(values):
    with pytest.raises(ValueError):
        circle_exclusions(*values)

import pytest

from mower_navigation.world_model import (
    Bounds,
    Obstacle,
    ObstacleStore,
    build_occupancy_grid,
)


def test_obstacle_moves_and_bounces_inside_lawn():
    bounds = Bounds(-1.0, -1.0, 1.0, 1.0)
    obstacle = Obstacle('walker', 0.7, 0.0, 0.2, 1.0, 0.0)

    moved = obstacle.step(0.5, bounds)

    assert moved.x == pytest.approx(0.8)
    assert moved.velocity_x == -1.0


def test_store_supports_spawn_move_remove_and_reset():
    store = ObstacleStore(Bounds(-2.0, -2.0, 2.0, 2.0))
    first = Obstacle('box', 0.0, 0.0, 0.2)
    store.spawn(first)
    store.move(Obstacle('box', 1.0, 0.0, 0.2, 0.1, 0.0))

    assert store.obstacles[0].x == 1.0
    store.remove('box')
    assert store.obstacles == ()
    store.spawn(first)
    assert store.reset() == 1


def test_store_rejects_duplicate_and_out_of_bounds_obstacles():
    store = ObstacleStore(Bounds(-1.0, -1.0, 1.0, 1.0))
    store.spawn(Obstacle('box', 0.0, 0.0, 0.2))

    with pytest.raises(ValueError, match='already exists'):
        store.spawn(Obstacle('box', 0.2, 0.0, 0.2))
    with pytest.raises(ValueError, match='inside lawn'):
        store.spawn(Obstacle('outside', 0.95, 0.0, 0.2))


def test_occupancy_grid_marks_border_and_exclusion():
    width, height, data = build_occupancy_grid(
        Bounds(-1.0, -1.0, 1.0, 1.0),
        0.5,
        ((0.0, 0.0, 0.4),),
    )

    assert (width, height) == (4, 4)
    assert data[0] == 100
    assert data[1 * width + 1] == 100

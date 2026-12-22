import math

import pytest

from warehouse_robot_simulation.scenario import (
    DynamicActor,
    SUPPORTED_SCENARIOS,
    create_scenario_actors,
)


def test_all_scenarios_can_be_created():
    for scenario_name in SUPPORTED_SCENARIOS:
        assert isinstance(create_scenario_actors(scenario_name), list)


def test_mixed_traffic_contains_person_and_forklift():
    actors = create_scenario_actors('mixed_traffic')
    assert [actor.kind for actor in actors] == ['pedestrian', 'forklift']


def test_actor_moves_and_bounces_deterministically():
    actor = DynamicActor('test', 'pedestrian', 0.0, 0.0, 1.0, 0.0, 1.0, 0.1)
    actor.update(0.25)
    assert actor.x == pytest.approx(0.25)
    assert actor.y == pytest.approx(0.0)
    actor.update(1.0)
    assert actor.x == pytest.approx(0.75)
    assert actor.direction == -1.0
    assert actor.yaw == pytest.approx(math.pi)


def test_actor_reset_restores_start():
    actor = create_scenario_actors('pedestrian_crossing')[0]
    actor.update(2.0)
    actor.reset()
    assert actor.x == pytest.approx(actor.start_x)
    assert actor.y == pytest.approx(actor.start_y)
    assert actor.direction == 1.0


def test_actor_yields_before_entering_robot_clearance():
    actor = DynamicActor(
        'test', 'pedestrian', 0.0, 0.0, 1.0, 0.0, 1.0, 0.1
    )
    moved = actor.update_avoiding(0.2, 0.25, 0.0, 0.2)
    assert not moved
    assert actor.x == pytest.approx(0.0)
    assert actor.direction == -1.0


def test_forklift_route_keeps_charger_clear():
    forklift = create_scenario_actors('forklift_crossing')[0]
    charger = (-5.0, -3.1)
    clearance = forklift.radius + 0.22
    assert math.hypot(
        forklift.start_x - charger[0], forklift.start_y - charger[1]
    ) > clearance


def test_pedestrian_crossing_does_not_hit_initial_robot_pose():
    actor = create_scenario_actors('pedestrian_crossing')[0]
    actor.update(abs(actor.start_y) / actor.speed)
    robot_radius = 0.22
    assert math.hypot(actor.x, actor.y) > actor.radius + robot_radius


def test_unknown_scenario_is_rejected():
    with pytest.raises(ValueError):
        create_scenario_actors('not_a_scenario')

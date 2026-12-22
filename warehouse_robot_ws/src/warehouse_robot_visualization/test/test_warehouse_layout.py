from warehouse_robot_visualization.warehouse_layout import (
    MAP_ORIGIN_X,
    MAP_ORIGIN_Y,
    SCENARIO_STATIC_OBSTACLES,
    SHELVES,
    STATIONS,
    build_occupancy_data,
    grid_size,
    world_to_cell,
)


def test_grid_dimensions_match_data_length():
    width, height = grid_size()
    assert width == 240
    assert height == 160
    assert len(build_occupancy_data()) == width * height


def test_outer_corner_is_occupied_wall():
    width, _ = grid_size()
    column, row = world_to_cell(MAP_ORIGIN_X + 0.01, MAP_ORIGIN_Y + 0.01)
    assert build_occupancy_data()[row * width + column] == 100


def test_shelf_center_is_occupied():
    width, _ = grid_size()
    column, row = world_to_cell(SHELVES[0].x, SHELVES[0].y)
    assert build_occupancy_data()[row * width + column] == 100


def test_teaching_stations_are_free():
    width, _ = grid_size()
    data = build_occupancy_data()
    for x, y in STATIONS.values():
        column, row = world_to_cell(x, y)
        assert data[row * width + column] == 0


def test_aisle_block_scenario_adds_occupied_cells():
    obstacle = SCENARIO_STATIC_OBSTACLES['aisle_blocked'][0]
    width, _ = grid_size()
    column, row = world_to_cell(obstacle.x, obstacle.y)
    baseline = build_occupancy_data()
    blocked = build_occupancy_data(scenario_name='aisle_blocked')
    assert baseline[row * width + column] == 0
    assert blocked[row * width + column] == 100


def test_station_occupied_scenario_blocks_shipping_station():
    width, _ = grid_size()
    column, row = world_to_cell(*STATIONS['发货区 S01'])
    data = build_occupancy_data(scenario_name='station_occupied')
    assert data[row * width + column] == 100

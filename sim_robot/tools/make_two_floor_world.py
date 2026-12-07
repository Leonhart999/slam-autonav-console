#!/usr/bin/env python3
"""生成内置双层办公楼仿真场景 worlds/two_floor_office.sdf 与两层建图航点路线。

坐标单位为米，原点在每层中心，x 向东，y 向北：
- 一楼 (L1): 地面 z = 0.0 m，墙高 2.5 m (z ∈ [0.0, 2.5])
- 二楼 (L2): 地面 z = 4.0 m，墙高 2.5 m (z ∈ [4.0, 6.5])
- 共享电梯井道 `lift_1` 位于东侧 x ∈ [6.2, 8.0], y ∈ [-1.2, 1.2]，门朝西 (-x)。
  - 电梯交接点 (landing): (4.6, 0.0, yaw=0.0)
  - 轿厢停靠位 (car):     (7.0, 0.0, yaw=0.0)
- L1 与 L2 内部隔墙和障碍物刻意不同，确保激光扫描在两层有明显区分度，便于 AMCL 定位校验。

运行:
    python3 make_two_floor_world.py
可选导出示例 2D 导航栅格地图包（与本世界坐标严格一致）:
    python3 make_two_floor_world.py --export-demo <output_dir>
"""
import argparse
import json
import math
import os
from pathlib import Path

WALL_H = 2.5
WALL_T = 0.2
SLAB_T = 0.2
L2_Z = 4.0

GRAY = "0.75 0.75 0.75 1"
BLUE_GRAY = "0.62 0.70 0.78 1"
BROWN = "0.55 0.35 0.2 1"
SLAB_COLOR = "0.52 0.54 0.58 1"
LIFT_COLOR = "0.35 0.45 0.60 1"

# 每层共用外墙与东侧电梯井道 (x ∈ [-8, 8], y ∈ [-5, 5])
# 东墙在 y ∈ [-1.2, 1.2] 处为电梯井道，井道深 1.8 m (x ∈ [6.2, 8.0])，西侧敞开便于无 RMF 门控时也能直接进出演示
def shell_boxes(prefix):
    return [
        (f"{prefix}_wall_north", 0.0, 5.0, 16.0 + WALL_T, WALL_T, WALL_H, GRAY),
        (f"{prefix}_wall_south", 0.0, -5.0, 16.0 + WALL_T, WALL_T, WALL_H, GRAY),
        (f"{prefix}_wall_west", -8.0, 0.0, WALL_T, 10.0, WALL_H, GRAY),
        # 东侧外墙（南北两段，中间为电梯井道背墙）
        (f"{prefix}_wall_east", 8.0, 0.0, WALL_T, 10.0, WALL_H, GRAY),
        # 电梯井道南北隔墙 (x ∈ [6.2, 8.0], y = ±1.2)
        (f"{prefix}_shaft_north", 7.1, 1.2, 1.8, WALL_T, WALL_H, LIFT_COLOR),
        (f"{prefix}_shaft_south", 7.1, -1.2, 1.8, WALL_T, WALL_H, LIFT_COLOR),
        # 电梯厅前南北短翼墙 (x = 6.2, y ∈ [1.2, 5.0] 和 [-5.0, -1.2])，形成清晰的电梯门框
        (f"{prefix}_east_north", 6.2, 3.1, WALL_T, 3.8, WALL_H, GRAY),
        (f"{prefix}_east_south", 6.2, -3.1, WALL_T, 3.8, WALL_H, GRAY),
    ]


# L1 内部布局（接待区在西南 (-6.0, -3.0)，中间隔墙在 x = -1.0，门宽 2.4 m）
L1_BOXES = shell_boxes("l1") + [
    ("l1_wall_mid_south", -1.0, -3.1, WALL_T, 3.8, WALL_H, GRAY),
    ("l1_wall_mid_north", -1.0, 3.1, WALL_T, 3.8, WALL_H, GRAY),
    ("l1_wall_alcove", -5.8, 1.8, 4.4, WALL_T, WALL_H, GRAY),
    ("l1_desk_west", -4.8, -1.6, 1.2, 0.8, 0.9, BROWN),
    ("l1_box_east_south", 2.0, -3.2, 1.2, 1.0, 1.1, BROWN),
    ("l1_table_east_north", 2.4, 3.0, 2.0, 0.9, 0.8, BROWN),
]
L1_CYLINDERS = [
    ("l1_pillar_west", -3.0, 3.0, 0.35, WALL_H),
    ("l1_pillar_east", 3.6, -1.8, 0.35, WALL_H),
]

# L2 内部布局（研发区在西北 (-5.5, 2.5)，隔墙在 x = 0.8 且门偏南，与 L1 明显不同）
L2_BOXES = shell_boxes("l2") + [
    ("l2_wall_mid_north", 0.8, 2.2, WALL_T, 5.6, WALL_H, BLUE_GRAY),
    ("l2_wall_mid_south", 0.8, -3.9, WALL_T, 2.2, WALL_H, BLUE_GRAY),
    ("l2_wall_lab", -4.5, -1.0, 3.6, WALL_T, WALL_H, BLUE_GRAY),
    ("l2_rack_nw", -6.5, 0.8, 0.8, 1.6, 1.5, BROWN),
    ("l2_bench_sw", -4.5, -3.3, 2.0, 0.9, 0.9, BROWN),
    ("l2_island_east", 3.2, 2.6, 1.4, 1.2, 1.0, BROWN),
]
L2_CYLINDERS = [
    ("l2_pillar_nw", -2.2, 2.8, 0.40, WALL_H),
    ("l2_pillar_center", -1.8, -2.5, 0.35, WALL_H),
    ("l2_pillar_east", 3.5, -2.8, 0.35, WALL_H),
]

ROBOT_START = (-6.0, -3.0, 0.1, 0.0)

# 预标定点位（与世界坐标完全对齐，供示例包与测试使用）
DEMO_POINTS = {
    "L1": {
        "map": "demo_two_floor_L1",
        "rmf_floor": "L1",
        "z": 0.0,
        "points": [
            {
                "name": "lift_1",
                "kind": "lift",
                "x": 4.6,
                "y": 0.0,
                "yaw": 0.0,
                "car": {"x": 7.0, "y": 0.0, "yaw": 0.0},
            },
            {
                "name": "一楼接待区",
                "kind": "goal",
                "x": -6.0,
                "y": -3.0,
                "yaw": 0.0,
            },
            {
                "name": "一楼会议室",
                "kind": "goal",
                "x": -5.5,
                "y": 3.5,
                "yaw": 0.0,
            },
        ],
    },
    "L2": {
        "map": "demo_two_floor_L2",
        "rmf_floor": "L2",
        "z": L2_Z,
        "points": [
            {
                "name": "lift_1",
                "kind": "lift",
                "x": 4.6,
                "y": 0.0,
                "yaw": 0.0,
                "car": {"x": 7.0, "y": 0.0, "yaw": 0.0},
            },
            {
                "name": "二楼研发区",
                "kind": "goal",
                "x": -5.5,
                "y": 2.5,
                "yaw": 0.0,
            },
            {
                "name": "二楼测试台",
                "kind": "goal",
                "x": -4.5,
                "y": -2.0,
                "yaw": 0.0,
            },
        ],
    },
}


def box_xml(name, x, y, sx, sy, sz, rgba, z0=0.0):
    g = f"<box><size>{sx} {sy} {sz}</size></box>"
    zc = z0 + sz / 2.0
    return (
        f'    <model name="{name}"><static>true</static><pose>{x} {y} {zc} 0 0 0</pose>\n'
        f'      <link name="link">\n'
        f'        <collision name="c"><geometry>{g}</geometry></collision>\n'
        f'        <visual name="v"><geometry>{g}</geometry>'
        f'<material><ambient>{rgba}</ambient><diffuse>{rgba}</diffuse></material></visual>\n'
        f'      </link></model>\n'
    )


def cylinder_xml(name, x, y, r, h, z0=0.0, rgba=GRAY):
    g = f"<cylinder><radius>{r}</radius><length>{h}</length></cylinder>"
    zc = z0 + h / 2.0
    return (
        f'    <model name="{name}"><static>true</static><pose>{x} {y} {zc} 0 0 0</pose>\n'
        f'      <link name="link">\n'
        f'        <collision name="c"><geometry>{g}</geometry></collision>\n'
        f'        <visual name="v"><geometry>{g}</geometry>'
        f'<material><ambient>{rgba}</ambient><diffuse>{rgba}</diffuse></material></visual>\n'
        f'      </link></model>\n'
    )


def build_world_sdf(include_robot=True):
    rx, ry, rz, ryaw = ROBOT_START
    parts = [
        '<?xml version="1.0"?>\n'
        '<!-- 由 tools/make_two_floor_world.py 生成，双层办公楼（L1 z=0, L2 z=4.0） -->\n'
        '<sdf version="1.8">\n'
        '  <world name="two_floor_office">\n'
        '    <physics name="2ms" type="ignored">\n'
        '      <max_step_size>0.002</max_step_size>\n'
        '      <real_time_factor>1.0</real_time_factor>\n'
        '    </physics>\n'
        '    <plugin filename="ignition-gazebo-physics-system" name="ignition::gazebo::systems::Physics"/>\n'
        '    <plugin filename="ignition-gazebo-user-commands-system" name="ignition::gazebo::systems::UserCommands"/>\n'
        '    <plugin filename="ignition-gazebo-scene-broadcaster-system" name="ignition::gazebo::systems::SceneBroadcaster"/>\n'
        '    <plugin filename="ignition-gazebo-imu-system" name="ignition::gazebo::systems::Imu"/>\n'
        '    <plugin filename="ignition-gazebo-sensors-system" name="ignition::gazebo::systems::Sensors">\n'
        '      <render_engine>ogre2</render_engine>\n'
        '    </plugin>\n\n'
        '    <light type="directional" name="sun">\n'
        '      <cast_shadows>false</cast_shadows><pose>0 0 15 0 0 0</pose>\n'
        '      <diffuse>0.9 0.9 0.9 1</diffuse><direction>-0.3 0.2 -1</direction>\n'
        '    </light>\n\n'
        '    <model name="ground_l1"><static>true</static>\n'
        '      <link name="link">\n'
        '        <collision name="c"><geometry><plane><normal>0 0 1</normal><size>40 40</size></plane></geometry></collision>\n'
        '        <visual name="v"><geometry><plane><normal>0 0 1</normal><size>40 40</size></plane></geometry>\n'
        '          <material><ambient>0.5 0.5 0.5 1</ambient><diffuse>0.5 0.5 0.5 1</diffuse></material></visual>\n'
        '      </link></model>\n\n'
    ]
    # L1 建筑构件
    parts += [box_xml(*b, z0=0.0) for b in L1_BOXES]
    parts += [cylinder_xml(*c, z0=0.0, rgba=GRAY) for c in L1_CYLINDERS]

    # L2 楼板（顶面严格在 z = L2_Z = 4.0）
    parts.append(
        box_xml("floor_slab_l2", 0.0, 0.0, 16.6, 10.6, SLAB_T, SLAB_COLOR, z0=L2_Z - SLAB_T)
    )
    # L2 建筑构件
    parts += [box_xml(*b, z0=L2_Z) for b in L2_BOXES]
    parts += [cylinder_xml(*c, z0=L2_Z, rgba=BLUE_GRAY) for c in L2_CYLINDERS]

    if include_robot:
        parts.append(
            f'\n    <include>\n'
            f'      <uri>model://sim_robot</uri>\n'
            f'      <pose>{rx} {ry} {rz} 0 0 {ryaw}</pose>\n'
            f'    </include>\n'
        )
    parts.append('  </world>\n</sdf>\n')
    return "".join(parts)


def rasterize_floor_pgm(boxes, cylinders, resolution=0.05, pad=0.5):
    """将单层几何精确光栅化为 ROS 2D 占据栅格 PGM (P5) 与 map.yaml 元数据。"""
    min_x, max_x = -8.0 - pad, 8.0 + pad
    min_y, max_y = -5.0 - pad, 5.0 + pad
    width = int(round((max_x - min_x) / resolution))
    height = int(round((max_y - min_y) / resolution))
    # 默认未知(205)；建筑外墙内部全部标记为自由空间(254)，再把墙/家具标记为占据(0)
    grid = bytearray([205] * (width * height))

    def set_pixel(col, row, val):
        if 0 <= col < width and 0 <= row < height:
            grid[row * width + col] = val

    def fill_rect(x0, x1, y0, y1, val):
        c0 = max(0, int(math.floor((x0 - min_x) / resolution)))
        c1 = min(width - 1, int(math.ceil((x1 - min_x) / resolution)))
        r_bottom = int(math.floor((y0 - min_y) / resolution))
        r_top = int(math.ceil((y1 - min_y) / resolution))
        row_lo = max(0, height - 1 - r_top)
        row_hi = min(height - 1, height - 1 - r_bottom)
        for r in range(row_lo, row_hi + 1):
            base = r * width
            for c in range(c0, c1 + 1):
                grid[base + c] = val

    # 建筑内部已知自由空间（含电梯井道内部）
    fill_rect(-7.9, 6.1, -4.9, 4.9, 254)
    fill_rect(6.1, 7.9, -1.1, 1.1, 254)

    # 墙体与矩形障碍
    for _, cx, cy, sx, sy, _, _ in boxes:
        fill_rect(cx - sx / 2.0, cx + sx / 2.0, cy - sy / 2.0, cy + sy / 2.0, 0)

    # 圆柱立柱
    for _, cx, cy, rad, _ in cylinders:
        c0 = max(0, int(math.floor((cx - rad - min_x) / resolution)))
        c1 = min(width - 1, int(math.ceil((cx + rad - min_x) / resolution)))
        r_lo = max(0, height - 1 - int(math.ceil((cy + rad - min_y) / resolution)))
        r_hi = min(height - 1, height - 1 - int(math.floor((cy - rad - min_y) / resolution)))
        r2 = rad * rad
        for r in range(r_lo, r_hi + 1):
            wy = min_y + (height - 0.5 - r) * resolution
            for c in range(c0, c1 + 1):
                wx = min_x + (c + 0.5) * resolution
                if (wx - cx) ** 2 + (wy - cy) ** 2 <= r2:
                    set_pixel(c, r, 0)

    header = f"P5\n{width} {height}\n255\n".encode("ascii")
    pgm_bytes = header + bytes(grid)
    yaml_text = (
        "image: map.pgm\n"
        "mode: trinary\n"
        f"resolution: {resolution}\n"
        f"origin: [{min_x:.3f}, {min_y:.3f}, 0.0]\n"
        "negate: 0\n"
        "occupied_thresh: 0.65\n"
        "free_thresh: 0.25\n"
    )
    grid_meta = {
        "resolution": resolution,
        "width": width,
        "height": height,
        "origin": [round(min_x, 3), round(min_y, 3), 0.0],
    }
    return pgm_bytes, yaml_text, grid_meta


def write_routes(config_dir: Path):
    l1_route = """# 双层办公楼 一楼 (L1) 自动建图航点路线
waypoint_driver:
  ros__parameters:
    waypoints: [
      -6.0, -3.0,
      -3.0, -3.2,
      -2.2, 0.0,
      -5.5, 0.2,
      -6.2, 3.5,
      -2.5, 0.5,
      0.5, 0.0,
      4.4, 0.0,
      4.4, 2.8,
      0.8, 1.5,
      1.2, -1.2,
      4.6, 0.0
    ]
    speed: 0.45
    goal_tolerance: 0.35
"""
    l2_route = """# 双层办公楼 二楼 (L2) 自动建图航点路线
waypoint_driver:
  ros__parameters:
    waypoints: [
      4.6, 0.0,
      3.5, -1.0,
      0.8, -1.8,
      -2.5, -1.8,
      -5.5, -2.5,
      -6.5, -1.8,
      -3.0, 0.5,
      -5.2, 2.8,
      -2.0, 0.8,
      0.8, -1.6,
      4.2, -0.4,
      4.6, 0.0
    ]
    speed: 0.45
    goal_tolerance: 0.35
"""
    (config_dir / "route_two_floor_L1.yaml").write_text(l1_route, encoding="utf-8")
    (config_dir / "route_two_floor_L2.yaml").write_text(l2_route, encoding="utf-8")


def export_demo_bundle(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    # 导出静态 SDF（去掉 sim_robot 供 SceneLibrary.import_scene 使用，spawn 由接口参数指定）
    (out_dir / "two_floor_office_static.sdf").write_text(
        build_world_sdf(include_robot=False), encoding="utf-8"
    )
    floors_spec = [
        ("L1", L1_BOXES, L1_CYLINDERS),
        ("L2", L2_BOXES, L2_CYLINDERS),
    ]
    building_floors = []
    for floor_name, boxes, cylinders in floors_spec:
        spec = DEMO_POINTS[floor_name]
        m_dir = out_dir / spec["map"]
        m_dir.mkdir(parents=True, exist_ok=True)
        pgm, yml, grid_meta = rasterize_floor_pgm(boxes, cylinders)
        (m_dir / "map.pgm").write_bytes(pgm)
        (m_dir / "map.yaml").write_text(yml, encoding="utf-8")
        building_floors.append(
            {
                "name": floor_name,
                "map": spec["map"],
                "rmf_floor": spec["rmf_floor"],
                "z": spec["z"],
                "points": spec["points"],
                "grid": grid_meta,
            }
        )
    bundle = {
        "preset": "two_floor_office",
        "spawn": list(ROBOT_START),
        "floors": building_floors,
        "lifts": {"lift_1": {"enabled": True, "rmf_name": "lift_1"}},
    }
    (out_dir / "demo_bundle.json").write_text(
        json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Exported demo bundle to {out_dir}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--export-demo", type=str, default="", help="Export demo maps & bundle into this directory")
    args = parser.parse_args()

    here = Path(__file__).resolve().parent
    worlds_dir = here.parent / "worlds"
    config_dir = here.parent / "config"
    worlds_dir.mkdir(parents=True, exist_ok=True)
    config_dir.mkdir(parents=True, exist_ok=True)

    sdf_path = worlds_dir / "two_floor_office.sdf"
    sdf_path.write_text(build_world_sdf(include_robot=True), encoding="utf-8")
    write_routes(config_dir)
    print(f"Wrote {sdf_path} and route_two_floor_L1/L2.yaml")

    if args.export_demo:
        export_demo_bundle(Path(args.export_demo))


if __name__ == "__main__":
    main()

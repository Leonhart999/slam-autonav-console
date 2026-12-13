"""导航目标校验、地图原点和可供批次复用的航点文件。"""
import json
import math
import os
import time
import uuid

import yaml

from .console_control import ControlError
from .nav_mission import MAX_GOALS


def inside(g, x, y):
    """Point inside a map grid (origin may be rotated)."""
    ox, oy, oyaw = g['origin']
    dx, dy = x - ox, y - oy
    u = dx * math.cos(oyaw) + dy * math.sin(oyaw)
    v = -dx * math.sin(oyaw) + dy * math.cos(oyaw)
    return 0 <= u <= g['width'] * g['resolution'] and 0 <= v <= g['height'] * g['resolution']


def parse_goals(body, g):
    """[(x, y, yaw)] from {"goals": [{x, y, yaw}, ...]}, every point finite and inside grid g."""
    goals = body.get('goals') if isinstance(body, dict) else None
    if not isinstance(goals, list) or not 1 <= len(goals) <= MAX_GOALS:
        raise ControlError(400, 'navigation_goals_invalid', max=MAX_GOALS)
    out = []
    for i, p in enumerate(goals, 1):
        try:
            x, y, yaw = (float(p[k]) for k in ('x', 'y', 'yaw'))
        except (TypeError, KeyError, ValueError):
            raise ControlError(400, 'navigation_goals_invalid', max=MAX_GOALS)
        if not all(math.isfinite(v) for v in (x, y, yaw)):
            raise ControlError(400, 'navigation_pose_invalid')
        if not inside(g, x, y):
            raise ControlError(400, 'navigation_pose_outside', x=round(x, 2), y=round(y, 2))
        out.append((round(x, 3), round(y, 3), round(math.atan2(math.sin(yaw), math.cos(yaw)), 4)))
    return out


def map_meta(asset):
    p = asset['_yaml'].parent / 'meta.json'
    if asset['_yaml'].name != 'map.yaml' or not p.is_file():
        return {}
    try:
        meta = json.loads(p.read_text(encoding='utf-8'))
        return meta if isinstance(meta, dict) else {}
    except (OSError, ValueError):
        return {}


class NavigationGoals:
    def __init__(self, nav_maps, simulation, runs_dir, goal_timeout, map_origin):
        self.nav_maps = nav_maps
        self.simulation = simulation
        self.runs_dir = runs_dir
        self.goal_timeout = goal_timeout
        self.map_origin = map_origin

    def origin(self, asset):
        return self.map_origin(map_meta(asset), self.runs_dir, self.simulation.command())

    # ---- Waypoint lists saved next to the map: ~/maps/<name>/goals.yaml. ROS parameter format, so
    # `ros2 run lidar_nav nav_goals --ros-args --params-file goals.yaml` runs the same list in batch experiments.
    def _path(self, name):
        path = self.nav_maps.resolve(name)
        if path.name != 'map.yaml':
            raise ControlError(409, 'navigation_goals_flat', name=name)
        return path.parent / 'goals.yaml'

    def load(self, name):
        path = self._path(name)
        if not path.is_file():
            return {'goals': [], 'saved': None}
        try:
            p = (yaml.safe_load(path.read_text(encoding='utf-8')) or {})['/**']['ros__parameters']
            flat = [float(v) for v in p['goals']]
            yaws = [float(v) for v in p.get('yaws') or []]
            goals = [{'x': flat[i], 'y': flat[i + 1], 'yaw': yaws[i // 2] if i // 2 < len(yaws) else 0.0}
                     for i in range(0, len(flat) - 1, 2)]
        except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError) as e:
            raise ControlError(400, 'navigation_goals_unreadable', name=name, reason=str(e))
        return {'goals': goals, 'saved': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(path.stat().st_mtime))}

    def save(self, name, body):
        path = self._path(name)
        asset = self.nav_maps.assets(name)
        goals = parse_goals(body, asset['grid'])
        origin, source = self.map_origin(map_meta(asset), self.runs_dir,
                                         self.simulation.world_cmd_for_preset(asset['preset']))
        params = {'goals': [v for x, y, _ in goals for v in (x, y)], 'yaws': [yaw for _, _, yaw in goals],
                  'timeout': self.goal_timeout}
        if origin:
            params.update(start_x=round(origin[0], 4), start_y=round(origin[1], 4), start_yaw=round(origin[2], 5))
        text = (f'# Waypoints of map {name}, saved by robot_console on {time.strftime("%Y-%m-%d %H:%M:%S")}.\n'
                '# goals: x1, y1, x2, y2, ... in the map frame (m); yaws: heading at each goal (rad).\n'
                f'# start_*: world pose of the map origin ({source or "unknown"}), used to compare with ground truth.\n'
                '# Batch run: ros2 run lidar_nav nav_goals --ros-args --params-file goals.yaml -p use_sim_time:=true\n'
                + yaml.safe_dump({'/**': {'ros__parameters': params}}, default_flow_style=None, sort_keys=False))
        try:
            tmp = path.with_name(f'.goals-{uuid.uuid4().hex}.tmp')
            try:
                tmp.write_text(text, encoding='utf-8')
                os.replace(tmp, path)
            finally:
                tmp.unlink(missing_ok=True)
        except OSError as e:
            raise ControlError(500, 'navigation_record_failed', reason=str(e))
        return self.load(name)

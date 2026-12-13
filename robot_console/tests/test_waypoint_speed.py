"""Backend tests for auto-waypoint speed configuration, startup override, and live updates."""
import math
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest

from fastapi import HTTPException

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console.process_manager import ProcessManager
from robot_console.server import create_app


class _FakeNode:
    def __init__(self):
        self.speeds = []

    def snapshot(self):
        return {'clock': None, 'topics': [], 'tf': {'expected': [], 'other': []}, 'nodes': []}

    def create_subscription(self, *args, **kwargs):
        return None

    def create_timer(self, *args, **kwargs):
        return None

    def estop(self):
        return []

    def get_logger(self):
        return SimpleNamespace(warn=lambda *a: None, info=lambda *a: None)

    def set_waypoint_speed(self, speed):
        self.speeds.append(float(speed))


class _FakeMapping:
    def __init__(self, runs_dir):
        self.stacks = {'sim': 'sim', 'slam': 'fastlio', 'waypoints': 'waypoints'}
        self.profiles = {'fastlio': {}}
        self.runs_dir = runs_dir

    def status(self):
        return {'state': 'idle', 'run': None}

    def select(self, _name):
        pass

    def reset(self):
        pass


class _FakeTeleop:
    def lock(self):
        pass

    def status(self):
        return {'active': False, 'locked': False, 'busy': False, 'v': 0.0, 'w': 0.0,
                'max_v': 5.0, 'max_w': 1.2, 'recommended_v': [0.5, 3.0]}


class _FakeLibrary:
    def status(self):
        return {'state': 'idle'}

    def set_profiles(self, *args, **kwargs):
        pass


class _FakeNavMaps:
    solids = None


class _FakeNavData:
    def reset(self, enabled=False):
        pass

    def cancel_goal(self):
        pass

    def set_speed_limit(self, _v):
        pass


class _FakePlayback:
    stack = 'playback'
    sim_stacks = {'sim'}
    roots = []

    def player_active(self):
        return False

    def status(self):
        return {'state': 'idle'}

    def set_profiles(self, *args, **kwargs):
        pass


def _endpoint(app, path, method='POST'):
    for route in app.routes:
        if getattr(route, 'path', None) == path and method in getattr(route, 'methods', set()):
            return route.endpoint
    raise AssertionError(f'route {method} {path} not found')


class TestWaypointSpeed(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        shipped = Path(__file__).resolve().parents[1] / 'config' / 'console.yaml'
        cfg = {
            'config_files': [str(shipped)],
            'server': {'status_rate': 2.0, 'log_dir': str(root / 'logs'), 'web_dist': str(root / 'web'), 'venv': '~/venvs/console'},
            'mapping': {
                'maps_dir': str(root / 'maps'),
                'runs_dir': str(root / 'runs'),
                'scenes_dir': str(root / 'scenes'),
                'default_preset': 'warehouse',
                'stacks': {'sim': 'sim', 'slam': 'fastlio', 'waypoints': 'waypoints'},
            },
            'evaluation': {'results_dir': str(root / 'results')},
            'playback': {'user_sensor_profiles_file': str(root / 'sensor_profiles.yaml')},
            'navigation': {'stack': 'navigation'},
            'teleop': {'max_v': 5.0, 'max_w': 1.2, 'recommended_v': [0.5, 3.0]},
            'waypoints': {
                'default_speed': 0.5,
                'min_speed': 0.1,
                'max_speed': 4.0,
                'recommended_v': [0.5, 2.5],
            },
            'presets': {
                'warehouse': {
                    'label': {'zh': '仓库', 'en': 'Warehouse'},
                    'description': {'zh': '', 'en': ''},
                    'waypoints': True,
                    'args': {
                        'waypoints': ['--params-file', '/tmp/route_warehouse.yaml'],
                    },
                },
            },
            'stacks': {
                'sim': {'cmd': ['sleep', '30'], 'stop_on_estop': True},
                'fastlio': {'cmd': ['sleep', '30'], 'stop_on_estop': True},
                'waypoints': {
                    'cmd': ['sleep', '30'],
                    'stop_on_estop': True,
                },
                'navigation': {'cmd': ['sleep', '30'], 'stop_on_estop': True},
            },
        }
        self.node = _FakeNode()
        self.procs = ProcessManager(cfg['stacks'], str(root / 'logs'), self.node)
        playback = _FakePlayback()
        playback.roots = [str(root / 'bags')]
        self.app = create_app(
            cfg, self.node, self.procs, _FakeMapping(str(root / 'runs')), _FakeTeleop(),
            _FakeLibrary(), _FakeNavMaps(), _FakeNavData(), playback,
        )
        self.set_speed = _endpoint(self.app, '/api/mapping/waypoints/speed', 'POST')
        self.start_stack = _endpoint(self.app, '/api/stacks/{name}/start', 'POST')
        self.stop_stack = _endpoint(self.app, '/api/stacks/{name}/stop', 'POST')

    def tearDown(self):
        self.procs.stop_all()
        self.tmp.cleanup()

    def test_live_speed_update_and_validation(self):
        res = self.set_speed(speed=1.35)
        self.assertEqual(res['speed'], 1.35)
        self.assertEqual(res['min_speed'], 0.1)
        self.assertEqual(res['max_speed'], 4.0)
        self.assertEqual(res['recommended_v'], [0.5, 2.5])
        self.assertEqual(self.node.speeds, [1.35])

        for bad in (0.05, 4.5, math.nan, math.inf, -1.0):
            with self.assertRaises(HTTPException) as ctx:
                self.set_speed(speed=bad)
            self.assertEqual(ctx.exception.status_code, 400)
            self.assertEqual(ctx.exception.detail['code'], 'waypoint_speed_invalid')

    def test_start_waypoints_passes_max_speed_after_params_file(self):
        self.start_stack('waypoints', preset='warehouse', origin='mapping', speed=1.75)
        stack = self.procs.get('waypoints')
        self.assertEqual(stack.run_cmd[-4:], ['--params-file', '/tmp/route_warehouse.yaml', '-p', 'max_speed:=1.75'])
        self.assertEqual(self.node.speeds[-1], 1.75)
        self.stop_stack('waypoints')

    def test_start_waypoints_rejects_out_of_range_speed(self):
        with self.assertRaises(HTTPException) as ctx:
            self.start_stack('waypoints', preset='warehouse', origin='mapping', speed=9.9)
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertEqual(ctx.exception.detail['code'], 'waypoint_speed_invalid')
        self.assertEqual(self.procs.get('waypoints').state(), 'idle')


if __name__ == '__main__':
    unittest.main()

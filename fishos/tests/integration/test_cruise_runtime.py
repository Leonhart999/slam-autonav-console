"""Cruise state machine regressions with fake actions; never creates ROS nodes."""
from concurrent.futures import Future
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import TestCase
from unittest.mock import patch
import time

from fanmao_navigation.navigation import Navigation, check_route_version, resolve_route


def done(value):
    future = Future()
    future.set_result(value)
    return future


class CruiseTests(TestCase):
    def make_nav(self, dwell=3, repeat=1):
        n = Navigation.__new__(Navigation)
        n.route_goals = [dict(name='A', regionId='a', dwell=dwell, target=dict(x=0., y=0., yaw=0.)),
                         dict(name='B', regionId='b', dwell=dwell, target=dict(x=1., y=0., yaw=0.))]
        n.task = dict(id='route', name='巡检', routeName='巡检', status='running',
                      target=n.route_goals[0]['target'], startedAt=time.time()*1000,
                      waypointIndex=1, routeCycle=1, routeRepeat=repeat, timeout=30.,
                      stationResults=[], pausedSeconds=0., distance=1., recoveries=0,
                      message='正在导航')
        n.route_index = n.route_cycle = n.route_attempt = 0
        n.route_repeat = repeat
        n.route_pause_pending = n.route_in_dwell = False
        n.route_dwell_remaining = n.route_dwell_until = 0.
        n.route_clock_at = n.station_started = 100.
        n.station_deadline, n.deadline = 130., 1000.
        n.worker = NS(submit=lambda *args: done(None))
        n.writes, n.job, n.stopping = [], None, None
        n.status, n.error, n.confirmed = 'ready', '', True
        n.poll_prepared_session = n.poll_lifecycle = n.poll_view = n.poll_auto = lambda _: None
        n.localization_error = n.ready_error = lambda: ''
        n.view_at, n.seed_at = 100., 0
        n.node = NS(children={}, log=lambda _: None, get_clock=lambda: NS(now=lambda: NS(to_msg=lambda: None)))
        n.pose, n.path, n.revision, n.route_revision = dict(x=1., y=0., yaw=0.), Path('/tmp/map.yaml'), 'm1', 'r1'
        n.active_goals = set()
        n.guard_enabled, n.guard_at, n.desktop_at, n.heartbeat_at = True, 100., 100., 100.
        n.heartbeat = NS(publish=lambda _: None)
        n.guard = NS(call_async=lambda _: Future())
        n.enable_future = n.disable_future = n.goal_future = n.goal_handle = n.result_future = n.cancel_future = None
        n.cancel_sent = False
        n.plan, n.failure_reason = [], ''
        n.lock = None
        n.saved = []
        n.log_history = lambda: n.saved.append(n.task['status'])
        n.disable = lambda: setattr(n, 'guard_enabled', False)
        return n

    def poll(self, n, at):
        n.desktop_at = n.guard_at = at
        with patch('fanmao_navigation.navigation.time.monotonic', return_value=at): n.poll()

    def test_last_station_waits_before_completing(self):
        n = self.make_nav(dwell=5)
        n.route_index = 1
        n.task.update(waypointIndex=2, target=n.route_goals[1]['target'])
        n.result_future = done(NS(status=4))
        self.poll(n, 101.)
        self.assertEqual(n.task['status'], 'dwell')
        self.assertEqual(n.task['stationResults'][0]['index'], 2)
        self.assertFalse(n.guard_enabled)
        self.poll(n, 105.)
        self.assertEqual(n.task['status'], 'dwell')
        self.assertEqual(n.task['dwellRemaining'], 1.)
        self.poll(n, 106.)
        self.assertEqual(n.task['status'], 'succeeded')

    def test_pause_freezes_dwell_and_deadlines(self):
        n = self.make_nav(dwell=10)
        n.result_future = done(NS(status=4))
        self.poll(n, 100.)
        with patch('fanmao_navigation.navigation.time.monotonic', return_value=103.): n.pause_route()
        self.assertEqual(n.route_dwell_remaining, 7.)
        self.poll(n, 160.)
        self.assertEqual(n.task['status'], 'paused')
        self.assertEqual(n.deadline, 1057.)
        n.check_route_resume = lambda: None
        with patch('fanmao_navigation.navigation.time.monotonic', return_value=160.): n.resume_route()
        self.poll(n, 160.)
        self.assertEqual(n.route_dwell_until, 167.)
        self.poll(n, 166.)
        self.assertEqual(n.task['status'], 'dwell')
        self.poll(n, 167.)
        self.assertEqual(n.route_index, 1)
        self.assertEqual(n.task['status'], 'enabling')

    def test_arrival_racing_pause_preserves_station_and_dwell(self):
        n = self.make_nav(dwell=5)
        n.route_pause_pending = True
        n.task['status'] = 'pausing'
        n.result_future = done(NS(status=4))
        self.poll(n, 101.)
        self.assertEqual(n.route_index, 0)
        self.assertEqual(n.task['status'], 'paused')
        self.assertEqual(n.route_dwell_remaining, 5.)

    def test_failure_waits_for_user_skip_then_advances(self):
        n = self.make_nav()
        n.result_future = done(NS(status=6))
        self.poll(n, 101.)
        self.assertEqual(n.task['status'], 'route_blocked')
        self.assertFalse(n.guard_enabled)
        self.assertEqual(n.route_index, 0)
        self.poll(n, 300.)
        self.assertEqual(n.task['status'], 'route_blocked')
        n.check_route_resume = lambda: None
        with patch('fanmao_navigation.navigation.time.monotonic', return_value=300.): n.route_action('skip')
        self.poll(n, 300.)
        self.assertEqual(n.route_index, 1)
        self.assertEqual(n.task['status'], 'enabling')
        self.assertEqual([r['outcome'] for r in n.task['stationResults']], ['failed', 'skipped'])

    def test_retry_requires_stop_confirmation_and_current_map(self):
        n = self.make_nav()
        n.task['status'] = 'route_blocked'
        with self.assertRaisesRegex(ValueError, '停止'): n.route_action('retry')
        n.guard_enabled = False
        with patch('fanmao_navigation.navigation.load_document', return_value=dict(revision='changed', mapRevision='m1')):
            with self.assertRaisesRegex(ValueError, '变化'): check_route_version(n.path, n.revision, n.route_revision)
        n.ready_error = lambda: '定位失效'
        with self.assertRaisesRegex(ValueError, '定位'): n.route_action('skip')
        n.ready_error = lambda: ''
        with patch('fanmao_navigation.navigation.load_document', return_value=dict(revision='r1', mapRevision='m1')), patch('fanmao_navigation.navigation.time.monotonic', return_value=200.):
            n.route_action('retry')
        self.poll(n, 200.)
        self.assertEqual(n.station_deadline, 230.)
        self.assertEqual(n.route_index, 0)

    def test_station_timeout_cancels_before_offering_retry(self):
        n = self.make_nav()
        cancelled = []
        n.goal_handle = NS(cancel_goal_async=lambda: cancelled.append(True) or Future())
        self.poll(n, 131.)
        self.assertEqual(n.task['status'], 'cancelling')
        self.assertEqual(cancelled, [True])
        n.result_future = done(NS(status=5))
        self.poll(n, 132.)
        self.assertEqual(n.task['status'], 'route_blocked')
        self.assertFalse(n.guard_enabled)

    def test_rejection_after_user_cancel_does_not_offer_retry(self):
        n = self.make_nav()
        n.task['status'] = 'sending'
        n.goal_future = Future()
        with patch('fanmao_navigation.navigation.time.monotonic', return_value=101.): n.cancel()
        n.goal_future.set_result(NS(accepted=False))
        self.poll(n, 102.)
        self.assertEqual(n.task['status'], 'cancelled')

    def test_cycle_wrap_has_final_dwell_and_correct_progress(self):
        n = self.make_nav(dwell=0, repeat=2)
        n.route_index = 1
        n.task['waypointIndex'] = 2
        n.result_future = done(NS(status=4))
        self.poll(n, 101.)
        self.assertEqual(n.task['status'], 'enabling')
        self.assertEqual(n.task['routeCycle'], 2)
        self.assertEqual(n.task['waypointIndex'], 1)

    def test_sensor_loss_cannot_be_skipped(self):
        n = self.make_nav()
        n.task['status'] = 'route_blocked'
        n.guard_enabled = False
        n.ready_error = lambda: '雷达数据过期'
        self.poll(n, 101.)
        self.assertEqual(n.task['status'], 'failed')
        with self.assertRaises(ValueError): n.route_action('skip')

    def test_cancel_during_version_validation_never_reenables(self):
        n = self.make_nav()
        n.guard_enabled = False
        n.task['status'] = 'route_blocked'
        future = Future()
        n.worker = NS(submit=lambda *args: future)
        n.route_action('retry')
        self.assertTrue(n.task['routeChecking'])
        with patch('fanmao_navigation.navigation.time.monotonic', return_value=101.): n.cancel()
        future.set_result(None)
        self.poll(n, 102.)
        self.assertEqual(n.task['status'], 'cancelled')
        self.assertIsNone(n.enable_future)

    def test_per_station_heading_and_dwell_are_validated(self):
        params = dict(revision='r', waypoints=[dict(regionId='a', dwell=7, yaw=1.5), dict(regionId='b', dwell=0)])
        pose = dict(x=0., y=0., yaw=0.)
        with patch('fanmao_navigation.navigation.resolve_target', return_value=('A', pose)):
            result = resolve_route(params, Path('/tmp/map.yaml'), 'm')
            self.assertEqual(result[0]['target']['yaw'], 1.5)
            self.assertEqual(result[1]['target']['yaw'], 0.)
            self.assertEqual(result[0]['dwell'], 7.)
            self.assertEqual(pose['yaw'], 0.)
            for heading in (True, float('nan'), 4):
                params['waypoints'][0]['yaw'] = heading
                with self.assertRaises(ValueError): resolve_route(params, Path('/tmp/map.yaml'), 'm')

    def test_late_photo_after_cancel_cannot_advance_route(self):
        import threading
        n = self.make_nav(dwell=0)
        n.route_goals[0]['capture'] = True
        with patch('fanmao_navigation.navigation.time.monotonic', return_value=101.):
            n.route_arrived(101.)
            pending, cancelled = Future(), threading.Event()
            n.photo_job = (pending, cancelled)
            n.cancel()
        pending.set_result(dict(path='/tmp/photo.jpg', uploadStatus='pending'))
        self.poll(n, 102.)
        self.assertTrue(cancelled.is_set())
        self.assertEqual(n.task['status'], 'cancelled')
        self.assertEqual(n.route_index, 0)
        self.assertIsNone(n.enable_future)

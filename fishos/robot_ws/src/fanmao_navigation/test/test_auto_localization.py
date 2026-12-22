"""Automatic localization state/guards without a ROS executor or physical robot."""
from concurrent.futures import Future
from types import SimpleNamespace as NS
import time
import unittest
from unittest.mock import patch
from geometry_msgs.msg import PoseWithCovarianceStamped
from fanmao_navigation.visualization import NavigationVisualization
from fanmao_navigation.navigation import Navigation


class AutoLocalizationTests(unittest.TestCase):
    def nav(self):
        nav = Navigation.__new__(Navigation)
        nav.visualization = NavigationVisualization()
        nav.reset_auto('waiting')
        nav.status, nav.task, nav.confirmed = 'localizing', None, False
        nav.seed_at, nav.started_wall = 0., time.time()-1
        nav.amcl, nav.pose, nav.scan_points = None, None, []
        nav.amcl_at = 0.
        nav.node = NS(log=lambda message: None)
        nav.future = Future()
        nav.global_localize = NS(service_is_ready=lambda: True, call_async=lambda request: nav.future)
        nav.auto_readiness = lambda now: ''
        return nav

    def begin(self, nav):
        nav.poll_auto(10.)
        nav.poll_auto(11.1)
        self.assertEqual(nav.auto_status, 'requesting')
        nav.future.set_result(NS())
        nav.poll_auto(11.2)
        self.assertEqual(nav.auto_status, 'searching')
        self.assertGreater(nav.seed_at, 0)
        self.assertFalse(nav.confirmed)

    def test_reset_needs_ack_and_stable_distinct_samples_then_manual_confirmation(self):
        nav = self.nav()
        self.begin(nav)
        now = time.time()
        nav.seed_at = now-3
        nav.started_wall = now-4
        for stamp in (now-2, now-1, now):
            msg = PoseWithCovarianceStamped()
            msg.header.frame_id = 'map'
            msg.header.stamp.sec, msg.header.stamp.nanosec = int(stamp), int(stamp % 1 * 1e9)
            msg.pose.pose.orientation.w = 1.
            for i in (0, 7, 35): msg.pose.covariance[i] = .02
            nav.on_amcl(msg)
            nav.on_amcl(msg)  # Duplicated frames cannot count as new observations.
        self.assertEqual(len(nav.auto_samples), 3)
        nav.pose, nav.scan_points = nav.amcl, [[1., 1.]]
        nav.poll_auto(12.)
        self.assertEqual(nav.auto_status, 'review')
        self.assertFalse(nav.confirmed)
        # Motion after explicit confirmation must not restart global localization.
        nav.status, nav.confirmed = 'ready', True
        msg.pose.pose.position.x = 1.
        nav.on_amcl(msg)
        self.assertEqual(nav.auto_status, 'review')
        self.assertTrue(nav.confirmed)

    def test_no_ack_requires_environment_close_and_blocks_manual_seed(self):
        nav = self.nav()
        nav.poll_auto(10.); nav.poll_auto(11.1); nav.poll_auto(17.)
        self.assertEqual(nav.status, 'error')
        self.assertEqual(nav.auto_status, 'failed')
        with self.assertRaises(ValueError): nav.initial_pose(dict(x=0,y=0,yaw=0))
        with self.assertRaises(ValueError): nav.auto_localize()
        nav.future.set_result(NS())
        nav.poll_auto(18.)
        self.assertEqual(nav.seed_at, 0)

    def test_service_exceptions_fail_closed(self):
        for synchronous in (True, False):
            nav = self.nav()
            if synchronous:
                def fail(request): raise RuntimeError('service unavailable')
                nav.global_localize.call_async = fail
            else:
                nav.future.set_exception(RuntimeError('service unavailable'))
            nav.poll_auto(10.); nav.poll_auto(11.1); nav.poll_auto(11.2)
            self.assertEqual(nav.status, 'error')
            self.assertEqual(nav.auto_status, 'failed')
            self.assertFalse(nav.confirmed)
            self.assertEqual(nav.seed_at, 0)

    def test_review_becomes_unconfirmed_search_when_sensors_are_lost(self):
        nav = self.nav(); self.begin(nav)
        nav.auto_status, nav.auto_deadline = 'review', 12.
        nav.auto_readiness = lambda now: '雷达数据缺失'
        nav.poll_auto(50.)
        self.assertEqual(nav.auto_status, 'searching')
        self.assertEqual(nav.auto_deadline, 80.)
        self.assertFalse(nav.confirmed)
        self.assertFalse(nav.auto_samples)

    def test_failed_search_can_retry_but_not_confirm(self):
        nav = self.nav(); self.begin(nav)
        nav.poll_auto(42.)
        self.assertEqual(nav.auto_status, 'failed')
        self.assertIsNone(nav.pose)
        self.assertEqual(nav.seed_at, 0)
        nav.auto_localize()
        self.assertEqual(nav.auto_status, 'waiting')
        self.assertFalse(nav.confirmed)

    def test_missing_sensor_and_external_control_never_reset(self):
        for reason in ('雷达数据缺失', '检测到速度控制程序'):
            nav = self.nav()
            nav.auto_readiness = lambda now: reason
            nav.poll_auto(10.); nav.poll_auto(41.)
            self.assertEqual(nav.auto_status, 'failed')
            self.assertIsNone(nav.auto_future)

    def test_real_readiness_checks_motion_and_velocity_publishers(self):
        nav = self.nav()
        del nav.auto_readiness
        nav.sensor_error = lambda: ''
        nav.map_matches = True
        nav.lifecycle = {'map_server': (3, 10.), 'amcl': (3, 10.)}
        nav.node.pose = dict(linear=.1, angular=0.)
        self.assertIn('静止', nav.auto_readiness(10.))
        nav.node.pose['linear'] = 0.
        nav.node.get_node_names_and_namespaces = lambda: []
        nav.node.count_publishers = lambda topic: 1
        self.assertIn('控制程序', nav.auto_readiness(10.))

    def test_manual_seed_clears_auto_search_and_requires_confirmation(self):
        nav = self.nav(); self.begin(nav)
        nav.sensor_error = lambda: ''
        nav.node.pose = dict(linear=0., angular=0.)
        nav.node.get_clock = lambda: NS(now=lambda: NS(to_msg=lambda: PoseWithCovarianceStamped().header.stamp))
        messages = []
        nav.initial = NS(get_subscription_count=lambda: 1, publish=messages.append)
        nav.grid = None
        with patch('fanmao_navigation.navigation.check_target'):
            nav.initial_pose(dict(x=.2, y=.1, yaw=0.))
        self.assertEqual(nav.auto_status, 'idle')
        self.assertFalse(nav.confirmed)
        self.assertEqual(len(messages), 1)


if __name__ == '__main__': unittest.main()

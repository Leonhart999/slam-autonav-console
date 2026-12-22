"""Navigation data and asynchronous cancellation regressions; no ROS node started."""
from concurrent.futures import Future
import math
from pathlib import Path
from types import SimpleNamespace as NS
import tempfile
import time
import unittest

from geometry_msgs.msg import PoseWithCovarianceStamped
from fanmao_navigation.navigation import Navigation, checked_pose, read_session, resolve_target
from fanmao_navigation.region_store import load_document, save_document


class NavigationPolicyTests(unittest.TestCase):
    def test_arrival_records_actual_error_instead_of_old_path_feedback(self):
        for pose, expected in ((dict(x=.02, y=-.01), math.hypot(.02, .01)),
                               (dict(x=0., y=0.), 0.), (None, None),
                               (dict(x=math.nan, y=0.), None)):
            nav = Navigation.__new__(Navigation)
            nav.task = dict(status='running', startedAt=time.time()*1000,
                            target=dict(x=0., y=0., yaw=0.), distance=.11)
            nav.pose, nav.lock = pose, None
            events = []
            nav.disable = lambda: events.append('disable')
            nav.log_history = lambda: events.append('history')
            nav.node = NS(log=lambda message: None)
            nav.finish('succeeded', '已到达目标停车点')
            self.assertEqual(nav.task['distance'], expected)
            self.assertEqual(nav.task['status'], 'succeeded')
            self.assertEqual(events, ['disable', 'history'])

    def test_ros_covariance_and_stale_pose(self):
        nav = Navigation.__new__(Navigation)
        nav.status, nav.started_wall, nav.seed_at = 'localizing', time.time()-2, time.time()-1
        nav.reset_auto()
        nav.amcl = None
        msg = PoseWithCovarianceStamped()
        msg.header.frame_id, msg.header.stamp.sec = 'map', int(time.time())
        msg.pose.pose.orientation.w = 1.
        msg.pose.covariance[0] = msg.pose.covariance[7] = msg.pose.covariance[35] = .02
        nav.on_amcl(msg)
        self.assertIsNotNone(nav.amcl, 'numpy.float64 covariance is valid ROS data')
        msg.pose.covariance[0], msg.pose.covariance[7] = -8.3e-15, -1.2e-15
        nav.on_amcl(msg)
        self.assertIsNotNone(nav.amcl, 'AMCL variance round-off is still valid')
        msg.pose.covariance[0] = -1e-9
        nav.on_amcl(msg)
        self.assertIsNone(nav.amcl, 'Only floating-point round-off may be tolerated')
        msg.pose.covariance[0] = .3
        nav.on_amcl(msg)
        self.assertIsNone(nav.amcl)
        msg.pose.covariance[0] = -.1
        nav.on_amcl(msg)
        self.assertIsNone(nav.amcl)
        msg.pose.covariance[0] = .02
        msg.header.stamp.sec -= 10
        nav.on_amcl(msg)
        self.assertIsNone(nav.amcl)

    def test_waiting_feedback_and_failure_reason_belong_to_current_task(self):
        nav = Navigation.__new__(Navigation)
        now = time.time()
        nav.task = dict(id='current', status='running', startedAt=now*1000,
                        recoveries=0, distance=None, message='正在导航')
        nav.wait_goals, nav.waiting, nav.failure_reason, nav.plan = set(), False, '', []
        stamp = lambda value: NS(sec=int(value), nanosec=int(value%1*1e9))
        item = lambda at, status=2: NS(status=status, goal_info=NS(stamp=stamp(at), goal_id=NS(uuid=[1]*16)))
        nav.on_wait(NS(status_list=[item(now-5)]))
        self.assertFalse(nav.waiting, 'An earlier task cannot trigger waiting')
        nav.task['status'] = 'sending'
        nav.on_wait(NS(status_list=[item(now+.1)]))
        self.assertTrue(nav.waiting, 'Wait may begin before the navigation acceptance arrives')
        nav.task['status'] = 'running'
        nav.on_wait(NS(status_list=[item(now+.1)]))
        self.assertEqual(nav.task['recoveries'], 1)
        self.assertIn('停车等待', nav.task['message'])
        nav.feedback('current', NS(feedback=NS(distance_remaining=0., number_of_recoveries=0)))
        self.assertIsNone(nav.task['distance'], 'No path feedback must not pretend to have arrived')
        self.assertEqual(nav.task['recoveries'], 1)
        nav.on_wait(NS(status_list=[item(now+.1, 4)]))
        self.assertIn('重新规划', nav.task['message'])
        warn = lambda at, name: NS(stamp=stamp(at), name=name, level=30,
                                  msg='failed to generate a valid path')
        nav.on_ros_log(warn(now-1, 'planner_server'))
        nav.on_ros_log(warn(now+.1, 'unrelated_node'))
        self.assertEqual(nav.failure_reason, '')
        nav.on_ros_log(warn(now+.1, 'planner_server'))
        self.assertIn('无法规划', nav.failure_reason)

    def test_stale_scan_diagnostics_and_invalid_pose_remain_blocked(self):
        nav = Navigation.__new__(Navigation)
        nav.sensor_error = lambda: ''
        nav.map_matches, nav.auto_status, nav.seed_at = True, 'idle', time.time()-10
        nav.amcl, nav.amcl_error, nav.localization_scan_at = None, '', 0.
        self.assertIn('定位雷达', nav.localization_error())
        nav.localization_scan_at = time.time()
        self.assertIn('AMCL', nav.localization_error())
        nav.amcl_error = '协方差无效'
        self.assertEqual(nav.localization_error(), '协方差无效')
        nav.amcl, nav.amcl_at = dict(x=0,y=0,yaw=0), time.time()
        nav.pose, nav.scan_points = nav.amcl, [[1,1]]
        nav.status, nav.navigation_scan_at = 'ready', 0.
        self.assertIn('导航雷达', nav.ready_error())

    def test_late_ack_cancels_only_owned_handle_without_resurrecting_task(self):
        nav = Navigation.__new__(Navigation)
        nav.task = dict(status='failed')
        nav.enable_future, nav.goal_future = Future(), Future()
        events = []
        nav.disable = lambda: events.append('disable')
        nav.node = NS(log=lambda message: events.append(message))
        handle = NS(accepted=True, cancel_goal_async=lambda: events.append('cancel own goal'))
        nav.goal_future.set_result(handle)
        nav.enable_future.set_result(NS(success=True))
        nav.reap_late_requests()
        self.assertEqual(events, ['disable', 'disable', 'cancel own goal'])
        self.assertEqual(nav.task['status'], 'failed')
        self.assertIsNone(nav.goal_future)
        self.assertIsNone(nav.enable_future)

    def test_invalid_goal_input(self):
        for value in (None, {}, {'x':True,'y':0,'yaw':0}, {'x':0,'y':0,'yaw':math.nan}):
            with self.assertRaises(ValueError): checked_pose(value)
        self.assertEqual(checked_pose(dict(x=0,y=1,yaw=0)), dict(x=0.,y=1.,yaw=0.))

    def prepared_navigation(self):
        nav = Navigation.__new__(Navigation)
        nav.root = Path('/tmp/project')
        nav.status, nav.error = 'preparing', ''
        nav.prepared_session = ('map.yaml', 'grid', 'revision', 'signature', 'keepout.yaml', 'speed.yaml', 'zones-v1')
        nav.recovery_deadline = 18
        nav.sensor_error = lambda: ''
        nav.startup_conflicts = lambda: []
        calls = []
        nav.node = NS(pose=dict(linear=0., angular=0.),
                      mapping=NS(buffer=NS(clear=lambda: calls.append('clear'))),
                      start_service=lambda *args: calls.append(args))
        return nav, calls

    def test_recovery_waits_for_graph_then_rechecks_sensors_and_motion(self):
        nav, calls = self.prepared_navigation()
        nav.startup_conflicts = lambda: ['/amcl']
        nav.poll_prepared_session(10)
        self.assertEqual(calls, [])
        self.assertEqual(nav.status, 'preparing')
        nav.startup_conflicts = lambda: []
        nav.poll_prepared_session(11)
        self.assertEqual(nav.status, 'starting_localization')
        self.assertEqual(calls[1][0], 'localization')
        self.assertIsNone(nav.prepared_session)
        for error in ('里程计数据缺失', ''):
            nav, calls = self.prepared_navigation()
            nav.sensor_error = lambda: error
            nav.node.pose['linear'] = .1
            nav.poll_prepared_session(11)
            self.assertEqual(nav.status, 'error')
            self.assertEqual(calls, [])

    def test_remaining_external_conflict_is_named_and_cancel_never_launches(self):
        nav, calls = self.prepared_navigation()
        nav.startup_conflicts = lambda: ['/amcl', '/map_server']
        nav.poll_prepared_session(18)
        self.assertEqual(nav.status, 'error')
        self.assertIn('/amcl', nav.error)
        self.assertIn('/map_server', nav.error)
        self.assertEqual(calls, [])
        nav, calls = self.prepared_navigation()
        nav.status = 'stopping'
        nav.poll_prepared_session(11)
        self.assertEqual(calls, [])

    def test_target_revision_region_and_legacy_map_checks(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'map.yaml'
            image = path.with_suffix('.pgm')
            image.write_bytes(b'P5\n80 80\n255\n'+bytes([254])*6400)
            path.write_text('image: map.pgm\nresolution: 0.05\norigin: [-2.0, -1.0, 0.0]\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.25\n')
            doc = load_document(path)
            doc['regions'] = [dict(id='room',name='房间',polygon=[[0,0],[1,0],[1,1],[0,1]],target=dict(x=.5,y=.5,yaw=0.))]
            doc = save_document(doc)
            params = dict(path=str(path),mapRevision=doc['mapRevision'],revision=doc['revision'],regionName='房间')
            self.assertEqual(resolve_target(params,path,doc['mapRevision'])[0], '房间')
            for patch in ({'revision':'wrong'}, {'mapRevision':'wrong'}, {'regionName':'missing'}, {'path':'/other/map.yaml'}):
                with self.assertRaises(ValueError): resolve_target({**params,**patch},path,doc['mapRevision'])
            custom = dict(path=str(path),mapRevision=doc['mapRevision'],target=dict(x=0.,y=.5,yaw=1.))
            self.assertEqual(resolve_target(custom,path,doc['mapRevision'])[1], custom['target'])
            image.write_bytes(b'P5\n# fanmao SLAM map\n80 80\n255\n'+bytes([205])*6400)
            with self.assertRaisesRegex(ValueError,'变化'): read_session(path,doc['mapRevision'])
            updated = load_document(path)
            with self.assertRaisesRegex(ValueError,'旧版地图'): read_session(path,updated['mapRevision'])


if __name__ == '__main__': unittest.main()

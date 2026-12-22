"""Nav2 Path transport contract with real ROS messages; no executor or hardware."""
import math
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch
from geometry_msgs.msg import PoseStamped, TransformStamped
from nav_msgs.msg import Path
from tf2_ros import TransformException
from fanmao_navigation.navigation import Navigation
from fanmao_navigation.visualization import NavigationVisualization


class VisualizationRosTests(unittest.TestCase):
    def setUp(self):
        self.nav = Navigation.__new__(Navigation)
        self.nav.task = dict(id='task', status='running', startedAt=99000, message='正在导航')
        self.nav.visualization = NavigationVisualization()
        self.nav.visualization.reset('task')
        self.nav.plan = []
        self.nav.waiting = False
        self.transforms = []
        transform = TransformStamped()
        transform.transform.translation.x = 10.
        transform.transform.translation.y = 20.
        transform.transform.rotation.z = math.sin(math.pi/4)
        transform.transform.rotation.w = math.cos(math.pi/4)
        def lookup(target, source, at):
            self.transforms.append((target, source, at.nanoseconds))
            return transform
        self.nav.node = NS(mapping=NS(buffer=NS(lookup_transform=lookup)))

    def message(self, frame='odom', stamp=100):
        msg = Path()
        msg.header.frame_id, msg.header.stamp.sec = frame, stamp
        for x, y in [(1., 0.), (2., 0.)]:
            pose = PoseStamped(); pose.pose.position.x, pose.pose.position.y = x, y
            msg.poses.append(pose)
        return msg

    def test_local_prediction_transforms_at_source_time(self):
        with patch('fanmao_navigation.navigation.time.time', return_value=100.1):
            self.nav.on_local_path(self.message())
        self.assertEqual(self.transforms, [('map', 'odom', 100000000000)])
        point = self.nav.visualization.local_path[0]
        self.assertAlmostEqual(point[0], 10.)
        self.assertAlmostEqual(point[1], 21.)

    def test_stale_previous_task_and_paused_paths_not_used(self):
        with patch('fanmao_navigation.navigation.time.time', return_value=100.1):
            for stamp in (98, 102): self.nav.on_local_path(self.message(stamp=stamp))
            self.nav.task['status'] = 'paused'
            self.nav.on_local_path(self.message())
        self.assertEqual(self.transforms, [])
        self.assertEqual(self.nav.visualization.local_path, [])

    def test_transform_failure_and_empty_path_clear_prediction(self):
        self.nav.visualization.local([[1, 2]], 100.)
        self.nav.node.mapping.buffer.lookup_transform = lambda *args: (_ for _ in ()).throw(TransformException('missing'))
        with patch('fanmao_navigation.navigation.time.time', return_value=100.1):
            self.nav.on_local_path(self.message())
        self.assertEqual(self.nav.visualization.local_path, [])

    def test_global_path_previous_task_and_wrong_frame_rejected(self):
        with patch('fanmao_navigation.navigation.time.time', return_value=100.1):
            self.nav.on_plan(self.message('map', 98))
            self.nav.on_plan(self.message('odom'))
            self.assertEqual(self.nav.plan, [])
            self.nav.on_plan(self.message('map'))
            self.assertEqual(self.nav.plan, [[1., 0.], [2., 0.]])
            self.nav.on_plan(self.message('map'))
        self.assertEqual(self.nav.visualization.plan_updates, 1)


if __name__ == '__main__': unittest.main()

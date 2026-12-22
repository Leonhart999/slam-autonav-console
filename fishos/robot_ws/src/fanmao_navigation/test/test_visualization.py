"""Pure visualization sampling: gaps, bounds, task identity and stale predictions."""
import math
import unittest
from fanmao_navigation.visualization import NavigationVisualization, bounded_path


class VisualizationTests(unittest.TestCase):
    def setUp(self):
        self.view = NavigationVisualization()
        self.task = dict(id='task', status='running', message='正在导航', recoveries=0)

    def sample(self, x, y, now):
        self.view.observe(self.task, dict(x=x, y=y), now, 100+now)

    def test_sample_bounds_and_travelled_length(self):
        self.sample(0, 0, 1.)
        self.sample(.005, 0, 1.1)
        self.sample(.03, 0, 1.25)
        self.sample(.03, .04, 1.5)
        data = self.view.state(101.5, True)
        self.assertEqual(len(data['trail']), 3)
        self.assertAlmostEqual(data['travelled'], .07)
        self.assertTrue(data['trail'][0]['breakBefore'])
        self.assertFalse(data['trail'][-1]['breakBefore'])

    def test_stationary_robot_does_not_generate_false_gap(self):
        for i in range(100): self.sample(0, 0, 1+i*.25)
        self.assertEqual(len(self.view.trail), 1)
        self.assertFalse(any(v['kind'] == 'gap' for v in self.view.events))

    def test_missing_pose_and_jumps_are_separate_segments(self):
        self.sample(0, 0, 1.)
        self.view.observe(self.task, None, 1.25, 101.25)
        self.sample(1, 1, 1.5)
        self.sample(4, 4, 1.75)
        self.assertEqual(self.view.distance, 0.)
        self.assertTrue(all(p['breakBefore'] for p in self.view.trail))
        self.assertEqual(self.view.events[-1]['kind'], 'gap')
        self.sample(4.01, 4.01, 3.)
        self.assertTrue(self.view.trail[-1]['breakBefore'])

    def test_invalid_points_and_task_identity_reset(self):
        self.sample(0, 0, 1.)
        self.sample(math.nan, 0, 1.25)
        self.sample(.03, 0, 1.5)
        self.assertEqual(self.view.distance, 0.)
        self.task = dict(self.task, id='new')
        self.sample(2, 2, 2.)
        data = self.view.state(102., True)
        self.assertEqual(data['taskId'], 'new')
        self.assertEqual(len(data['trail']), 1)
        self.assertEqual(data['planUpdates'], 0)

    def test_terminal_task_keeps_trace_without_new_samples(self):
        self.sample(0, 0, 1.)
        self.task.update(status='succeeded', message='已到达')
        self.sample(1, 1, 2.)
        self.assertEqual(len(self.view.trail), 1)
        self.assertEqual(self.view.events[-1]['message'], '已到达')

    def test_bounded_history_and_samples(self):
        for i in range(2100):
            self.task['message'] = f'记录{i}'
            self.sample(i*.025, 0, 1+i*.25)
        data = self.view.state(1000., True)
        self.assertEqual(len(data['trail']), 2000)
        self.assertTrue(data['trailTruncated'])
        self.assertEqual(len(data['events']), 40)

    def test_path_geometry_updates_are_distinct_from_recovery(self):
        self.sample(0, 0, 1.)
        points = [[0, 0], [3, 4]]
        self.view.plan(points, 101.)
        self.view.plan(points, 102.)
        self.assertEqual(self.view.plan_updates, 1)
        self.assertEqual(self.view.plan_length, 5.)
        self.view.plan([[0, 0], [1, 1]], 103.)
        self.assertEqual(self.view.plan_updates, 2)
        self.assertEqual(self.task['recoveries'], 0)
        self.assertLessEqual(len(bounded_path([[i, i] for i in range(10000)])), 800)
        self.assertEqual(bounded_path([[i, i] for i in range(10000)])[-1], [9999, 9999])
        self.assertEqual(bounded_path([[0, math.nan]]), [])

    def test_expired_paused_prediction_removed(self):
        self.view.local([[1, 2], [3, 4]], 100.)
        self.assertEqual(len(self.view.state(100.5, True)['localPath']), 2)
        self.assertEqual(self.view.state(101.1, True)['localPath'], [])
        self.assertFalse(self.view.state(100.5, False)['localFresh'])
        self.view.local([[math.inf, 2]], 102.)
        self.assertEqual(self.view.state(102., True)['localPath'], [])


if __name__ == '__main__': unittest.main()

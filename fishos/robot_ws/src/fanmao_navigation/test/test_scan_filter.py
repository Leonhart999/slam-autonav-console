import json
import math
from pathlib import Path
import tempfile
import unittest

from fanmao_navigation.scan_filter import SelfMask, load_self_mask, scan_distances, scan_view

from fanmao_bringup.paths import runtime_root

CONFIG = runtime_root() / 'config/lidar-self-mask.json'


class ScanFilterTests(unittest.TestCase):
    def setUp(self):
        self.mask = SelfMask(-81, 1, .15, .19)

    def distances(self, values, start=-81, increment=1, mask=True):
        return scan_distances(values, math.radians(start), math.radians(increment), .1, 8,
                              self.mask if mask else None)

    def test_camera_is_removed_but_other_points_in_the_frame_survive(self):
        self.assertEqual(self.distances([.168, 0, .4]), (.4, .168, 1))
        self.assertEqual(self.distances([.4, .4, .4]), (.4, .4, 0))

    def test_obstacles_outside_mask_still_trigger_clearance(self):
        for distance in (.12, .149, .191):
            nearest, _, ignored = self.distances([distance, .4])
            self.assertLess(nearest, .2)
            self.assertEqual(ignored, 0)
        for angle in (-83, -79, 0, 90):
            self.assertEqual(self.distances([.17], start=angle), (.17, .17, 0))
        self.assertEqual(self.distances([.168, .4, .12]), (.12, .12, 1))

    def test_no_hits_does_not_mean_clear_path(self):
        self.assertEqual(self.distances([.168, 0, float('inf'), float('nan')]), (None, .168, 1))
        self.assertEqual(self.distances([0, -.1, 9]), (None, None, 0))
        self.assertEqual(scan_distances([.4], 0, 0, .1, 8, self.mask), (None, None, 0))

    def test_mask_disabled_preserves_raw_nearest(self):
        self.assertEqual(self.distances([.168, .4], mask=False), (.168, .168, 0))

    def test_view_preserves_axes_mask_and_nearest_without_rewriting_input(self):
        ranges = [1, .5, float('inf'), 0]
        frame = scan_view(ranges, 0, math.pi/2, .1, 8, 1234)
        self.assertEqual(frame, dict(stampMs=1234, points=[[1., 0., False], [0., .5, False]], nearestIndex=1))
        self.assertEqual(ranges, [1, .5, float('inf'), 0])
        frame = scan_view([.168, .4], math.radians(-81), math.radians(1), .1, 8, 1234, self.mask)
        self.assertTrue(frame['points'][0][2])
        self.assertEqual(frame['nearestIndex'], 1)
        self.assertIsNone(scan_view([1], 0, 0, .1, 8, 1234))

    def test_bounded_view_keeps_nearest_when_decimating(self):
        ranges = [1.] * 5000
        ranges[-1] = .12
        frame = scan_view(ranges, -math.pi, math.pi/2500, .1, 8, 1234)
        self.assertLessEqual(len(frame['points']), 2049)
        nearest = frame['points'][frame['nearestIndex']]
        self.assertAlmostEqual(math.hypot(*nearest[:2]), .12, places=4)
        self.assertEqual(scan_view([0, math.inf], 0, .1, .1, 8, 1234)['points'], [])

    def test_negative_increment_and_equivalent_angle(self):
        self.assertEqual(self.distances([.168, 0, .4], increment=-1), (.4, .168, 1))
        self.assertEqual(self.distances([.168, .4], start=279), (.4, .168, 1))

    def test_bad_config_fails_instead_of_widening_mask(self):
        original = {**json.loads(CONFIG.read_text()), 'enabled': True}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'mask.json'
            for field, value in [('enabled', 'yes'), ('halfWidthDegrees', 180), ('maxDistance', 8),
                                 ('centerDegrees', float('nan')), ('minDistance', True)]:
                path.write_text(json.dumps({**original, field: value}))
                with self.assertRaises(ValueError): load_self_mask(path)
            path.write_text('{"enabled": false}')
            self.assertIsNone(load_self_mask(path))


if __name__ == '__main__': unittest.main()

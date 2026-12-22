"""Pure geometry checks: no ROS runtime or robot required."""
import math
import unittest
from scan_distances import summarize


class DistanceTests(unittest.TestCase):
    def test_directions_and_wraparound(self):
        values, _ = summarize([4, 3, 1, 2, 5], -math.pi, math.pi / 2, 0.1, 8)
        self.assertEqual([values[k].distance for k in ('Front', 'Left', 'Right', 'Back')], [1, 2, 3, 4])
        self.assertEqual(values['Nearest'].distance, 1)

    def test_invalid_returns_are_not_zero_distance(self):
        values, gap = summarize([0, float('nan'), float('inf'), 0.05, 9], -0.02, .01, .1, 8, front_extent=.2)
        self.assertTrue(all(v is None for v in values.values()))
        self.assertIsNone(gap)

    def test_sector_rejects_outside_points(self):
        values, _ = summarize([.2, 1, .1], math.radians(-10), math.radians(10), .1, 8)
        self.assertEqual(values['Front'].distance, 1)
        self.assertEqual(values['Nearest'].distance, .1)

    def test_bumper_gap_is_projected_x(self):
        _, gap = summarize([1], math.radians(5), .01, .1, 8, front_extent=.2)
        self.assertAlmostEqual(gap, math.cos(math.radians(5)) - .2)

    def test_empty_and_bad_metadata(self):
        values, _ = summarize([], 0, .01, .1, 8)
        self.assertIsNone(values['Nearest'])
        with self.assertRaises(ValueError):
            summarize([1], 0, 0, .1, 8)


if __name__ == '__main__':
    unittest.main()

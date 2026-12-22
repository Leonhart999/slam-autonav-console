from types import SimpleNamespace
import unittest
from unittest.mock import patch

from fanmao_device.bridge import Bridge


class SensorTimestampTests(unittest.TestCase):
    @patch('fanmao_device.bridge.time.monotonic', return_value=10)
    def test_only_recent_valid_packets_report_out_of_range_header_skew(self, _):
        clock = SimpleNamespace(now=lambda: SimpleNamespace(nanoseconds=100_000_000_000))
        node = SimpleNamespace(get_clock=lambda: clock, sensors={}, samples={'scan': []})
        missing = Bridge.sensor_state(node, 'scan')
        self.assertFalse(missing['fresh'])
        self.assertNotIn('stampSkewMs', missing)

        for receipt, stamp, valid, fresh, skew in [
            (9.95, 100.05, True, True, None),
            (9.95, 99.5, True, True, None),
            (9.95, 400.0, True, False, 300_000),
            (9.95, 98.75, True, False, -1250),
            (9.0, 98.75, True, False, None),
            (9.95, 400.0, False, False, None),
        ]:
            with self.subTest(receipt=receipt, stamp=stamp, valid=valid):
                node.sensors['scan'] = (receipt, stamp, valid)
                node.samples['scan'] = [receipt - 0.1, receipt]
                state = Bridge.sensor_state(node, 'scan')
                self.assertEqual(state['fresh'], fresh)
                self.assertEqual(state.get('stampSkewMs'), skew)
                self.assertEqual(state['hz'], 10.0 if receipt == 9.95 else 0)

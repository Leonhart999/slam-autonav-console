import json
import struct
from types import SimpleNamespace as NS
import unittest

from fanmao_device.battery import BatteryReading


def message(voltage=12.3, percentage=float('nan'), present=True, stamp=0, power_supply_status=0):
    return NS(voltage=voltage, percentage=percentage, present=present,
              header=NS(stamp=NS(sec=stamp, nanosec=0)), power_supply_status=power_supply_status)


class BatteryTests(unittest.TestCase):
    def test_no_data_and_voltage_only_never_invent_charge(self):
        reading = BatteryReading()
        self.assertEqual(reading.state(None, 100, 10)['status'], 'waiting')
        reading.update(message(), now=10)
        data = reading.state('/battery_state', 100, 11)
        self.assertEqual(data['status'], 'live')
        self.assertEqual(data['voltage'], 12.3)
        self.assertIsNone(data['percentage'])
        json.dumps(data, allow_nan=False)

    def test_percentage_zero_full_and_charging(self):
        reading = BatteryReading()
        for percentage in (0, .56, 1):
            reading.update(message(percentage=percentage, power_supply_status=1), now=10)
            data = reading.state('/battery_state', 100, 10)
            self.assertEqual(data['percentage'], percentage)
            self.assertEqual(data['powerStatus'], 1)

    def test_invalid_and_absent_values_cannot_be_shown_as_empty_battery(self):
        reading = BatteryReading()
        for percentage in (-1, 42, float('nan'), float('inf')):
            reading.update(message(voltage=float('nan'), percentage=percentage), now=10)
            data = reading.state('/battery_state', 100, 10)
            self.assertEqual(data['status'], 'invalid')
            self.assertIsNone(data['voltage'])
            self.assertIsNone(data['percentage'])
            json.dumps(data, allow_nan=False)
        reading.update(message(percentage=.8, present=False), now=10)
        data = reading.state('/battery_state', 100, 10)
        self.assertEqual(data['status'], 'absent')
        self.assertIsNone(data['percentage'])

    def test_stale_receipt_and_stale_or_future_header_hide_values(self):
        reading = BatteryReading()
        reading.update(message(percentage=.7), now=10)
        self.assertEqual(reading.state('/battery_state', 100, 310)['status'], 'live')
        data = reading.state('/battery_state', 100, 310.1)
        self.assertEqual(data['status'], 'stale')
        self.assertIsNone(data['percentage'])
        for stamp in (50, 405):
            reading.update(message(stamp=stamp), now=10)
            self.assertEqual(reading.state('/battery_state', 400, 10)['status'], 'stale')
        reading.update(message(stamp=100), now=11)
        self.assertEqual(reading.state('/battery_state', 400, 11)['status'], 'live')
        self.assertEqual(reading.state('/battery_state', 400.1, 11)['status'], 'stale')

    def test_100_second_reports_remain_visible_between_messages(self):
        reading = BatteryReading()
        for now in (0, 100, 200):
            reading.update(message(stamp=1000 + now), now=now)
            data = reading.state('/battery_state', 1000 + now + 99, now + 99)
            self.assertEqual(data['status'], 'live')
            self.assertEqual(data['voltage'], 12.3)
            self.assertEqual(data['ageMs'], 99000)
        reading.update(message(stamp=1500), now=500)
        self.assertEqual(reading.state('/battery_state', 1500, 500)['status'], 'live')

    def test_low_alert_requires_fresh_messages_and_has_recovery_hysteresis(self):
        reading = BatteryReading()

        def observe(now, percentage):
            reading.update(message(percentage=percentage, stamp=100 + now), now=now)
            return reading.state('/battery_state', 100 + now, now)['low']

        # One low packet, even re-rendered for five seconds, cannot trigger.
        self.assertFalse(observe(0, .15))
        self.assertFalse(reading.state('/battery_state', 105, 5)['low'])
        twenty_float32 = struct.unpack('f', struct.pack('f', .2))[0]
        for now in range(6, 11):
            self.assertFalse(observe(now, twenty_float32))
        self.assertTrue(observe(11, twenty_float32))
        self.assertTrue(observe(12, .24))
        for now in range(13, 18):
            self.assertTrue(observe(now, .25))
        self.assertFalse(observe(18, .25))

    def test_low_alert_rejects_replayed_stamps_and_resets_on_unknown_or_stale(self):
        reading = BatteryReading()
        for now in range(6):
            reading.update(message(percentage=.1, stamp=100), now=now)
            self.assertFalse(reading.state('/battery_state', 100 + now, now)['low'])
        for now in range(10, 16):
            reading.update(message(percentage=.1, stamp=100 + now), now=now)
            state = reading.state('/battery_state', 100 + now, now)
        self.assertTrue(state['low'])
        self.assertFalse(reading.state('/battery_state', 416, 316)['low'])
        for now in range(30, 36):
            reading.update(message(percentage=.1, stamp=0), now=now)
            state = reading.state('/battery_state', 100 + now, now)
        self.assertTrue(state['low'])
        for update in (message(percentage=.1, power_supply_status=1), message(), message(present=False)):
            reading.update(update, now=36)
            self.assertFalse(reading.state('/battery_state', 136, 36)['low'])

    def test_low_alert_transient_dips_do_not_accumulate(self):
        reading = BatteryReading()
        for now, percentage in enumerate([.1, .1, .21, .1, .1, .1, .1, .21, .1]):
            reading.update(message(percentage=percentage), now=now)
            self.assertFalse(reading.state('/battery_state', 100 + now, now)['low'])


if __name__ == '__main__': unittest.main()

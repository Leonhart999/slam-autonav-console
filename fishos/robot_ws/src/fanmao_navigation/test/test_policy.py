import unittest

from fanmao_navigation.policy import TeleopPolicy


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.policy = TeleopPolicy()
        self.session = self.policy.arm(10.0, '')

    def command(self, **updates):
        data = dict(session=self.session, sequence=1, linear=0.05, angular=0.0, sentAt=100000)
        data.update(updates)
        return self.policy.command(data, 10.1, 10.1, 100.1)

    def test_release_and_out_of_order_packets(self):
        self.command()
        self.command(sequence=3, linear=0)
        self.assertFalse(self.command(sequence=2))
        self.assertEqual(self.policy.linear, 0)

    def test_stop_revokes_old_lease_even_after_rearm(self):
        self.command()
        self.policy.stop()
        self.policy.arm(10.1, '')
        self.assertFalse(self.command(sequence=2))
        self.assertEqual(self.policy.linear, 0)

    def test_watchdog_latches_until_rearmed(self):
        self.command()
        self.assertEqual(self.policy.tick(10.41, ''), (0, 0))
        self.assertIsNone(self.policy.session)
        self.assertFalse(self.command(sequence=2))

    def test_sensor_failure_stops(self):
        self.command()
        self.assertEqual(self.policy.tick(10.2, '雷达数据过期'), (0, 0))
        self.assertEqual(self.policy.reason, '雷达数据过期')

    def test_invalid_input_revokes_lease(self):
        for updates in [dict(linear=0.11), dict(linear=-0.11), dict(angular=0.41),
                        dict(linear=float('nan')), dict(angular=float('inf')),
                        dict(linear=True), dict(sentAt=99000), dict(sentAt=101000)]:
            with self.subTest(updates=updates):
                self.session = self.policy.arm(10, '')
                with self.assertRaises(ValueError):
                    self.command(**updates)
                self.assertIsNone(self.policy.session)
                self.assertEqual(self.policy.linear, 0)

    def test_old_queued_command_rejected(self):
        with self.assertRaises(ValueError):
            self.policy.command(dict(session=self.session, sequence=1, linear=0.05, angular=0, sentAt=100000), 10.5, 10, 100)
        self.assertIsNone(self.policy.session)

    def test_backward_and_turn_limits(self):
        self.command(linear=-0.1, angular=-0.4)
        self.assertEqual(self.policy.tick(10.2, ''), (-0.1, -0.4))

    def test_arm_requires_healthy_devices(self):
        self.policy.stop()
        with self.assertRaises(ValueError):
            self.policy.arm(10, '另一个程序正在控制底盘')
        self.assertIsNone(self.policy.session)


if __name__ == '__main__':
    unittest.main()

"""Read-only BatteryState telemetry. Never estimate charge from voltage."""
import math
import time
from collections import deque

BATTERY_TIMEOUT = 300.0  # Allow three 100-second firmware reporting intervals.
BATTERY_TYPE = 'sensor_msgs/msg/BatteryState'


class BatteryLowAlert:
    """A notification only; never participates in motion permission checks."""
    def __init__(self):
        self.reset()

    def reset(self):
        self.low = False
        self.pending_since = None
        self.last_observation = None

    def observe(self, percentage, now):
        # A gap must not count toward either continuous confirmation period.
        if self.last_observation is not None and (now < self.last_observation or now - self.last_observation > 3):
            self.pending_since = None
        self.last_observation = now
        # ROS float32 may represent exactly 20% as 0.200000003.
        transitioning = percentage >= .25 - 1e-6 if self.low else percentage <= .20 + 1e-6
        if not transitioning:
            self.pending_since = None
        elif self.pending_since is None:
            self.pending_since = now
        elif now - self.pending_since >= 5:
            self.low = not self.low
            self.pending_since = None
        return self.low


class BatteryReading:
    def __init__(self):
        self.arrival = None
        self.stamp = 0.0
        self.voltage = self.percentage = None
        self.present = False
        self.power_status = 0
        self.alert = BatteryLowAlert()
        self.alert_arrival = None
        self.alert_stamp = None
        self.history = deque(maxlen=120)
        self.history_at = 0.0

    def update(self, msg, now=None):
        self.arrival = time.monotonic() if now is None else now
        self.stamp = msg.header.stamp.sec + msg.header.stamp.nanosec / 1e9
        self.present = bool(msg.present)
        self.voltage = float(msg.voltage) if math.isfinite(msg.voltage) and msg.voltage > 0 else None
        self.percentage = float(msg.percentage) if math.isfinite(msg.percentage) and 0 <= msg.percentage <= 1 else None
        self.power_status = msg.power_supply_status if msg.power_supply_status in (0, 1, 2, 3, 4) else 0
        # Record received telemetry, at most 1 Hz. Do not synthesize values or
        # derive state of charge from voltage when the firmware reports NaN.
        if self.voltage is not None and self.arrival - self.history_at >= 1.0:
            self.history_at = self.arrival
            self.history.append(dict(time=int(time.time() * 1000), voltage=self.voltage,
                                     percentage=self.percentage))

    def state(self, topic, clock_now, now=None):
        now = time.monotonic() if now is None else now
        age = None if self.arrival is None else max(0.0, now - self.arrival)
        if age is None:
            status = 'waiting'
        elif age > BATTERY_TIMEOUT or (self.stamp != 0 and not -1 <= clock_now - self.stamp <= BATTERY_TIMEOUT):
            status = 'stale'
        elif not self.present:
            status = 'absent'
        elif self.voltage is None and self.percentage is None:
            status = 'invalid'
        else:
            status = 'live'
        if status != 'live' or self.percentage is None or self.power_status == 1:
            self.alert.reset()
            self.alert_arrival = self.alert_stamp = None
        elif self.arrival != self.alert_arrival:
            # Re-rendering cached data and replaying a stamped message must not
            # advance the warning timer. Zero-stamped sources use receipt time.
            if self.stamp == 0 or self.alert_stamp is None or self.stamp > self.alert_stamp:
                self.alert.observe(self.percentage, self.arrival)
                self.alert_stamp = self.stamp
            self.alert_arrival = self.arrival
        return dict(status=status, topic=topic, ageMs=None if age is None else round(age * 1000),
                    voltage=self.voltage if status == 'live' else None,
                    percentage=self.percentage if status == 'live' else None,
                    powerStatus=self.power_status if status == 'live' else 0,
                    low=status == 'live' and self.alert.low,
                    history=list(self.history))


class BatteryMonitor:
    def __init__(self, node, topic=''):
        self.node = node
        self.requested_topic = topic.strip()
        self.topic = None
        self.subscription = None
        self.reading = BatteryReading()
        self.ambiguous = False
        # Discover late publishers without restarting the bridge. Separate timer
        # and timeout from odometry; firmware reports battery data every 100 s.
        self.timer = node.create_timer(2.0, self.discover)

    def discover(self):
        from sensor_msgs.msg import BatteryState
        from rclpy.qos import qos_profile_sensor_data
        candidates = [name for name, types in self.node.get_topic_names_and_types()
                      if types == [BATTERY_TYPE]
                      and (not self.requested_topic or name == self.requested_topic)
                      and self.node.count_publishers(name) > 0]
        self.ambiguous = len(candidates) > 1 or any(self.node.count_publishers(name) > 1 for name in candidates)
        topic = candidates[0] if len(candidates) == 1 and not self.ambiguous else None
        if topic == self.topic: return
        if self.subscription is not None:
            self.node.destroy_subscription(self.subscription)
            self.subscription = None
        self.topic = topic
        self.reading = BatteryReading()
        if topic:
            reading = self.reading
            self.subscription = self.node.create_subscription(BatteryState, topic, lambda msg: reading.update(msg), qos_profile_sensor_data)

    def state(self):
        result = self.reading.state(self.topic or self.requested_topic or None,
                                    self.node.get_clock().now().nanoseconds / 1e9)
        if self.ambiguous: result['status'] = 'ambiguous'
        return result

"""Proxy canonical sensor topics through one deterministic active fault."""

import copy
import heapq
import math

from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import BatteryState, Imu, LaserScan
from warehouse_robot_interfaces.msg import TransportFaultStatus
from warehouse_robot_interfaces.srv import (
    ApplyTransportFault,
    ClearTransportFault,
)

from warehouse_robot_transport_faults.fault_model import FaultModel


class TransportFaultNode(Node):
    """Typed proxy for the sensor inputs used by the training platform."""

    def __init__(self):
        super().__init__('warehouse_transport_faults')
        self.declare_parameter('raw_prefix', '/warehouse/raw')
        self.declare_parameter('flush_rate_hz', 100.0)
        prefix = str(self.get_parameter('raw_prefix').value).rstrip('/')
        rate = float(self.get_parameter('flush_rate_hz').value)
        if rate <= 0.0:
            raise ValueError('flush_rate_hz must be positive')
        self.model = FaultModel()
        self.expiry_time = None
        self.duration_sec = 0.0
        self.queue = []
        self.frozen_messages = {}
        self.sequence = 0

        self.topic_publishers = {
            'scan': self.create_publisher(LaserScan, '/scan', 10),
            'odom': self.create_publisher(Odometry, '/odom', 10),
            'battery': self.create_publisher(
                BatteryState, '/battery_state', 10
            ),
            'imu': self.create_publisher(Imu, '/imu/data', 10),
        }
        self.create_subscription(
            LaserScan,
            f'{prefix}/scan',
            lambda message: self._receive('scan', message),
            10,
        )
        self.create_subscription(
            Odometry,
            f'{prefix}/odom',
            lambda message: self._receive('odom', message),
            10,
        )
        self.create_subscription(
            BatteryState,
            f'{prefix}/battery_state',
            lambda message: self._receive('battery', message),
            10,
        )
        self.create_subscription(
            Imu,
            f'{prefix}/imu/data',
            lambda message: self._receive('imu', message),
            10,
        )
        qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.status_pub = self.create_publisher(
            TransportFaultStatus,
            '/warehouse/transport_fault_status',
            qos,
        )
        self.create_service(
            ApplyTransportFault,
            '/warehouse/transport_fault/apply',
            self.apply_fault,
        )
        self.create_service(
            ClearTransportFault,
            '/warehouse/transport_fault/clear',
            self.clear_fault,
        )
        self.create_timer(1.0 / rate, self.flush)
        self.create_timer(0.2, self.publish_status)
        self.publish_status()
        self.get_logger().info(
            f'Transport fault proxy ready: {prefix}/* -> canonical topics'
        )

    def _now(self):
        return self.get_clock().now().nanoseconds / 1_000_000_000

    def apply_fault(self, request, response):
        if request.duration_sec < 0.0:
            response.accepted = False
            response.message = 'duration_sec cannot be negative'
            return response
        try:
            self.model.configure(
                request.target,
                request.fault_type,
                request.value,
                request.seed,
            )
        except ValueError as error:
            response.accepted = False
            response.message = str(error)
            return response
        self.duration_sec = float(request.duration_sec)
        self.expiry_time = (
            self._now() + self.duration_sec
            if self.duration_sec > 0.0
            else None
        )
        self.queue.clear()
        self.frozen_messages.clear()
        response.accepted = True
        response.message = (
            f'{self.model.fault_type} enabled for {self.model.target}; '
            f'seed={self.model.seed}'
        )
        self.publish_status()
        self.get_logger().warning(response.message)
        return response

    def clear_fault(self, request, response):
        del request
        previous = self.model.fault_type
        self.model.deactivate()
        self.expiry_time = None
        self.duration_sec = 0.0
        self.queue.clear()
        self.frozen_messages.clear()
        response.success = True
        response.message = (
            f'transport fault {previous} cleared; '
            f'received={self.model.received_count}, '
            f'dropped={self.model.dropped_count}'
        )
        self.publish_status()
        self.get_logger().info(response.message)
        return response

    def _receive(self, target, message):
        decision = self.model.decide(target)
        if decision.drop:
            return
        forwarded = copy.deepcopy(message)
        if decision.freeze:
            if target not in self.frozen_messages:
                self.frozen_messages[target] = copy.deepcopy(forwarded)
            forwarded = copy.deepcopy(self.frozen_messages[target])
        if decision.stamp_offset_sec:
            self._shift_stamp(forwarded, decision.stamp_offset_sec)
        if decision.invalid_value:
            self._invalidate(target, forwarded)
        self._schedule(target, forwarded, decision.delay_sec)
        if decision.duplicate:
            self._schedule(target, copy.deepcopy(forwarded), 0.001)
            self.model.mark_duplicated()

    def _schedule(self, target, message, delay_sec):
        self.sequence += 1
        heapq.heappush(
            self.queue,
            (self._now() + max(float(delay_sec), 0.0), self.sequence, target, message),
        )

    def flush(self):
        now = self._now()
        if self.expiry_time is not None and now >= self.expiry_time:
            response = ClearTransportFault.Response()
            self.clear_fault(ClearTransportFault.Request(), response)
        while self.queue and self.queue[0][0] <= now:
            _, _, target, message = heapq.heappop(self.queue)
            self.topic_publishers[target].publish(message)
            self.model.mark_forwarded()

    @staticmethod
    def _shift_stamp(message, offset_sec):
        if not hasattr(message, 'header'):
            return
        stamp = message.header.stamp
        total = int(stamp.sec) * 1_000_000_000 + int(stamp.nanosec)
        total = max(total + int(float(offset_sec) * 1_000_000_000), 0)
        stamp.sec = total // 1_000_000_000
        stamp.nanosec = total % 1_000_000_000

    @staticmethod
    def _invalidate(target, message):
        if target == 'scan':
            if message.ranges:
                message.ranges[0] = math.nan
        elif target == 'odom':
            message.twist.twist.linear.x = math.nan
        elif target == 'battery':
            message.percentage = math.nan
        elif target == 'imu':
            message.angular_velocity.z = math.nan

    def publish_status(self):
        message = TransportFaultStatus()
        message.target = self.model.target
        message.fault_type = self.model.fault_type
        message.active = self.model.active
        message.value = self.model.value
        message.duration_sec = self.duration_sec
        message.remaining_sec = (
            max(self.expiry_time - self._now(), 0.0)
            if self.expiry_time is not None
            else 0.0
        )
        message.seed = self.model.seed
        message.received_count = self.model.received_count
        message.forwarded_count = self.model.forwarded_count
        message.dropped_count = self.model.dropped_count
        message.duplicated_count = self.model.duplicated_count
        message.stamp = self.get_clock().now().to_msg()
        self.status_pub.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = TransportFaultNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    except RuntimeError as error:
        if 'Unable to convert call argument to Python object' not in str(error):
            raise
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()

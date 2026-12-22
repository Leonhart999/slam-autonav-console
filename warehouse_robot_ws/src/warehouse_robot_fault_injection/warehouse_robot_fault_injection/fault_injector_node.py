"""Publish deterministic teaching faults through ROS 2 services."""

import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from warehouse_robot_interfaces.msg import FaultState
from warehouse_robot_interfaces.srv import ApplyFault, ClearFault


ALLOWED_FAULTS = {
    'battery_low',
    'front_obstacle',
    'imu_drift',
    'localization_drift',
    'obstacle_blind',
    'odom_jump',
    'phantom_obstacle',
    'scan_blind_all',
    'scan_dropout',
}


class FaultInjector(Node):
    """Manage one active, optionally time-bounded fault."""

    def __init__(self):
        super().__init__('fault_injector')
        qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.publisher = self.create_publisher(
            FaultState, '/fault_injection/state', qos
        )
        self.apply_service = self.create_service(
            ApplyFault, '/fault_injector/apply', self.apply_fault
        )
        self.clear_service = self.create_service(
            ClearFault, '/fault_injector/clear', self.clear_fault
        )
        self.active_fault = FaultState(
            fault_type='none', value=0.0, active=False
        )
        self.expiry_time = None
        self.timer = self.create_timer(0.1, self.check_expiry)
        self.publisher.publish(self.active_fault)
        self.get_logger().info(
            'Fault injector ready; allowed faults: '
            + ', '.join(sorted(ALLOWED_FAULTS))
        )

    def apply_fault(self, request, response):
        fault_type = request.fault_type.strip()
        if fault_type not in ALLOWED_FAULTS:
            response.accepted = False
            response.message = (
                f'unsupported fault {fault_type}; allowed: '
                + ', '.join(sorted(ALLOWED_FAULTS))
            )
            return response
        if request.duration_sec < 0.0:
            response.accepted = False
            response.message = 'duration_sec cannot be negative'
            return response

        self.active_fault = FaultState(
            fault_type=fault_type,
            value=request.value,
            active=True,
        )
        if request.duration_sec > 0.0:
            self.expiry_time = self._now_seconds() + request.duration_sec
        else:
            self.expiry_time = None
        self.publisher.publish(self.active_fault)
        response.accepted = True
        response.message = f'fault {fault_type} applied'
        self.get_logger().warning(response.message)
        return response

    def clear_fault(self, request, response):
        del request
        previous = self.active_fault.fault_type
        self.active_fault = FaultState(
            fault_type='none', value=0.0, active=False
        )
        self.expiry_time = None
        self.publisher.publish(self.active_fault)
        response.success = True
        response.message = f'fault {previous} cleared'
        self.get_logger().info(response.message)
        return response

    def check_expiry(self):
        if (
            self.expiry_time is not None
            and self._now_seconds() >= self.expiry_time
        ):
            request = ClearFault.Request()
            response = ClearFault.Response()
            self.clear_fault(request, response)

    def _now_seconds(self):
        return self.get_clock().now().nanoseconds / 1_000_000_000


def main(args=None):
    rclpy.init(args=args)
    node = FaultInjector()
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

"""Retrying lifecycle orchestration for Nav2 on resource-constrained hosts."""

import time

from lifecycle_msgs.msg import State, Transition
from lifecycle_msgs.srv import ChangeState, GetState
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from std_msgs.msg import Bool


class LifecycleOrchestrator(Node):
    """Configure and activate nodes while tolerating lost service replies."""

    def __init__(self):
        super().__init__('navigation_lifecycle_orchestrator')
        # An empty Python list is inferred as BYTE_ARRAY by rclpy Humble.
        self.declare_parameter('node_names', [''])
        self.declare_parameter('initial_delay_sec', 3.0)
        self.declare_parameter('node_timeout_sec', 45.0)
        self.node_names = [
            str(name) for name in self.get_parameter('node_names').value
        ]
        if not self.node_names:
            raise ValueError('node_names must not be empty')
        qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.ready_pub = self.create_publisher(
            Bool, '/warehouse/navigation_ready', qos
        )
        self.ready_pub.publish(Bool(data=False))

    def bringup(self):
        delay = float(self.get_parameter('initial_delay_sec').value)
        if delay > 0.0:
            time.sleep(delay)
        for node_name in self.node_names:
            self._bringup_node(node_name)
        self.ready_pub.publish(Bool(data=True))
        self.get_logger().info(
            'Navigation lifecycle nodes are active: '
            + ', '.join(self.node_names)
        )

    def _bringup_node(self, node_name):
        timeout = float(self.get_parameter('node_timeout_sec').value)
        deadline = time.monotonic() + timeout
        get_client = self.create_client(GetState, f'/{node_name}/get_state')
        change_client = self.create_client(
            ChangeState, f'/{node_name}/change_state'
        )
        while rclpy.ok() and time.monotonic() < deadline:
            state = self._get_state(get_client)
            if state == State.PRIMARY_STATE_ACTIVE:
                self.get_logger().info(f'{node_name} is active')
                return
            if state == State.PRIMARY_STATE_UNCONFIGURED:
                self._change_state(
                    change_client,
                    Transition.TRANSITION_CONFIGURE,
                    node_name,
                    'configure',
                )
            elif state == State.PRIMARY_STATE_INACTIVE:
                self._change_state(
                    change_client,
                    Transition.TRANSITION_ACTIVATE,
                    node_name,
                    'activate',
                )
            else:
                time.sleep(0.2)
        raise RuntimeError(
            f'{node_name} did not become active within {timeout:.1f}s'
        )

    def _get_state(self, client):
        if not client.wait_for_service(timeout_sec=1.0):
            return None
        future = client.call_async(GetState.Request())
        rclpy.spin_until_future_complete(self, future, timeout_sec=3.0)
        if not future.done():
            self._discard(client, future)
            return None
        try:
            return int(future.result().current_state.id)
        except Exception as error:  # pragma: no cover - transport boundary
            self.get_logger().warning(f'get_state failed: {error}')
            return None

    def _change_state(self, client, transition, node_name, operation):
        if not client.wait_for_service(timeout_sec=1.0):
            return False
        request = ChangeState.Request()
        request.transition.id = int(transition)
        future = client.call_async(request)
        rclpy.spin_until_future_complete(self, future, timeout_sec=8.0)
        if not future.done():
            self._discard(client, future)
            self.get_logger().warning(
                f'{node_name} {operation} response timed out; querying state'
            )
            return False
        try:
            return bool(future.result().success)
        except Exception as error:  # pragma: no cover - transport boundary
            self.get_logger().warning(
                f'{node_name} {operation} response failed: {error}'
            )
            return False

    @staticmethod
    def _discard(client, future):
        try:
            client.remove_pending_request(future)
        except Exception:
            pass


def main(args=None):
    rclpy.init(args=args)
    node = LifecycleOrchestrator()
    try:
        node.bringup()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    except RuntimeError as error:
        if 'Unable to convert call argument to Python object' not in str(error):
            raise
    except Exception as error:
        node.get_logger().fatal(str(error))
        raise
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()

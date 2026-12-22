"""Run a bounded WALK/TROT endurance mission and always return to STAND."""

import argparse
import time

import rclpy
from rclpy.node import Node

from quadruped_interfaces.msg import EnergyMetrics, SafetyState
from quadruped_interfaces.srv import SetState


class EnduranceMission(Node):
    def __init__(self):
        super().__init__("quadruped_endurance_mission")
        self.safety = None
        self.metrics = None
        self.client = self.create_client(SetState, "/quadruped/control/set_state")
        self.create_subscription(
            SafetyState, "/quadruped/safety_state", self._on_safety, 10
        )
        self.create_subscription(
            EnergyMetrics, "/quadruped/energy_metrics", self._on_metrics, 10
        )

    def _on_safety(self, message):
        self.safety = message

    def _on_metrics(self, message):
        self.metrics = message

    def wait_until_ready(self, timeout_seconds=30.0):
        deadline = time.monotonic() + timeout_seconds
        while rclpy.ok() and time.monotonic() < deadline:
            rclpy.spin_once(self, timeout_sec=0.1)
            if self.safety and self.safety.command_enabled and not self.safety.stop_latched:
                return
        reason = self.safety.reason if self.safety else "safety state not received"
        raise RuntimeError(f"safety gate not ready: {reason}")

    def set_state(self, target, linear_x=0.0):
        if not self.client.wait_for_service(timeout_sec=10.0):
            raise RuntimeError("/quadruped/control/set_state service unavailable")
        request = SetState.Request()
        request.target_state = target
        request.linear_x = float(linear_x)
        request.angular_z = 0.0
        future = self.client.call_async(request)
        rclpy.spin_until_future_complete(self, future, timeout_sec=10.0)
        response = future.result()
        if response is None or not response.accepted:
            message = response.message if response else "service timeout"
            raise RuntimeError(f"{target} rejected: {message}")

    def run(self, gait, speed, duration_seconds):
        self.wait_until_ready()
        self.set_state("STAND")
        settle_deadline = time.monotonic() + 1.0
        while rclpy.ok() and time.monotonic() < settle_deadline:
            rclpy.spin_once(self, timeout_sec=0.1)
        if gait != "STAND":
            self.set_state(gait, speed)
        try:
            deadline = time.monotonic() + duration_seconds
            next_log = time.monotonic()
            while rclpy.ok() and time.monotonic() < deadline:
                rclpy.spin_once(self, timeout_sec=0.1)
                if self.safety and self.safety.stop_latched:
                    raise RuntimeError(f"mission stopped by safety: {self.safety.reason}")
                if self.metrics and time.monotonic() >= next_log:
                    self.get_logger().info(
                        f"equivalent={self.metrics.equivalent_runtime_minutes:.2f} min, "
                        f"energy={self.metrics.consumed_energy_wh:.2f} Wh, "
                        f"power={self.metrics.instantaneous_power_w:.1f} W"
                    )
                    next_log = time.monotonic() + 5.0
        finally:
            if gait != "STAND" and not (self.safety and self.safety.stop_latched):
                self.set_state("STAND")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gait", choices=("STAND", "WALK", "TROT"), default="WALK")
    parser.add_argument("--speed", type=float, default=0.20)
    parser.add_argument("--actual-seconds", type=float, default=60.0)
    args = parser.parse_args()
    if args.actual_seconds <= 0.0:
        parser.error("--actual-seconds must be positive")
    rclpy.init(args=[])
    node = EnduranceMission()
    try:
        node.run(args.gait, args.speed, args.actual_seconds)
        if node.metrics:
            print(
                f"mission complete: {node.metrics.consumed_energy_wh:.3f} Wh, "
                f"{node.metrics.energy_per_km_wh:.3f} Wh/km"
            )
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

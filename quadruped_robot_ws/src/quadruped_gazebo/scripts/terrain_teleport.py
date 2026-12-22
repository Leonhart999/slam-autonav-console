#!/usr/bin/env python3
"""Place the quadruped at a versioned terrain entry pose."""

import argparse

from gazebo_msgs.srv import SetEntityState
import rclpy
from rclpy.node import Node
from std_srvs.srv import Empty

from quadruped_gazebo.terrain_presets import (
    quaternion_from_yaw,
    resolve_terrain_preset,
)


class TerrainTeleporter(Node):
    def __init__(self):
        super().__init__("quadruped_terrain_teleporter")
        self.client = self.create_client(SetEntityState, "/gazebo/set_entity_state")
        self.pause_client = self.create_client(Empty, "/pause_physics")
        self.unpause_client = self.create_client(Empty, "/unpause_physics")

    def _call(self, client, request, timeout_seconds, service_name):
        if not client.wait_for_service(timeout_sec=timeout_seconds):
            raise RuntimeError(f"{service_name} is not available")
        future = client.call_async(request)
        rclpy.spin_until_future_complete(self, future, timeout_sec=timeout_seconds)
        if not future.done() or future.result() is None:
            raise RuntimeError(f"{service_name} timed out")
        return future.result()

    def place(self, entity_name, preset, timeout_seconds):
        qz, qw = quaternion_from_yaw(preset.yaw)
        request = SetEntityState.Request()
        request.state.name = entity_name
        request.state.pose.position.x = preset.x
        request.state.pose.position.y = preset.y
        request.state.pose.position.z = preset.z
        request.state.pose.orientation.z = qz
        request.state.pose.orientation.w = qw
        request.state.reference_frame = "world"
        self._call(self.pause_client, Empty.Request(), timeout_seconds, "/pause_physics")
        try:
            response = self._call(
                self.client, request, timeout_seconds, "/gazebo/set_entity_state"
            )
            if not response.success:
                raise RuntimeError("Gazebo rejected the terrain placement request")
        finally:
            self._call(
                self.unpause_client, Empty.Request(), timeout_seconds, "/unpause_physics"
            )


def _arguments(args=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--terrain", required=True,
        help=("versioned terrain entry pose: hard_flat, low_friction, "
              "soft_ground, slope_up, or stairs_up"),
    )
    parser.add_argument("--entity", default="fanmao_quadruped")
    parser.add_argument("--timeout", type=float, default=5.0)
    return parser.parse_args(args)


def main(args=None):
    options = _arguments(args)
    preset = resolve_terrain_preset(options.terrain)
    rclpy.init(args=None)
    node = TerrainTeleporter()
    try:
        node.place(options.entity, preset, options.timeout)
        node.get_logger().info(
            f"placed {options.entity} at {preset.name}; "
            "physics was paused during placement; "
            f"recommended WALK linear_x={preset.recommended_speed:.2f}, "
            f"Gazebo unstable_deg={preset.recommended_unstable_deg:.1f}"
        )
    except RuntimeError as error:
        node.get_logger().error(str(error))
        raise SystemExit(1) from error
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()

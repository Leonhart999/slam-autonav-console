"""Map and ROS checks shared by region tools and the navigation guard."""
import time

import rclpy
from nav_msgs.msg import OccupancyGrid
from rclpy.qos import DurabilityPolicy, QoSProfile

from fanmao_navigation.map_geometry import check_target, map_signature, map_xy, yaw


def wait(node, condition, seconds=15):
    deadline = time.monotonic() + seconds
    while rclpy.ok() and time.monotonic() < deadline:
        if condition():
            return
        rclpy.spin_once(node, timeout_sec=0.05)
    raise RuntimeError('等待超时，请检查相关 ROS 节点、话题和服务。')


def get_map(node):
    received = []
    subscription = node.create_subscription(
        OccupancyGrid, '/map', received.append,
        QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
    try:
        wait(node, lambda: bool(received))
        grid = received[-1]
        if grid.header.frame_id != 'map' or grid.info.resolution <= 0:
            raise ValueError('需要坐标系为 map 的有效地图。')
        return grid
    finally:
        node.destroy_subscription(subscription)

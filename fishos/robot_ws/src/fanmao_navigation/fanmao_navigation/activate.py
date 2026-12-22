"""Activate Nav2 once, after allowing lifecycle service endpoints to match.

Humble's lifecycle manager can wait forever if Fast DDS drops a transition
response during discovery. The manager creates its clients with autostart
disabled; this helper gives those clients time to match before STARTUP.
It never enables the velocity guard or publishes motion commands.
"""
import sys
import time

import rclpy
from nav2_msgs.srv import ManageLifecycleNodes


def main():
    rclpy.init()
    node = rclpy.create_node('fishos_navigation_activate')
    client = node.create_client(
        ManageLifecycleNodes, '/lifecycle_manager_navigation/manage_nodes')
    future = None
    try:
        if not client.wait_for_service(timeout_sec=15.0):
            raise RuntimeError('等待导航生命周期管理服务超时。')
        node.get_logger().info('等待 3 秒完成导航生命周期服务发现；速度输出保持锁定。')
        deadline = time.monotonic() + 3.0
        while rclpy.ok() and time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
        if not rclpy.ok() or not client.service_is_ready():
            raise RuntimeError('导航启动已中断或生命周期管理服务不可用。')

        request = ManageLifecycleNodes.Request()
        request.command = ManageLifecycleNodes.Request.STARTUP
        future = client.call_async(request)
        deadline = time.monotonic() + 45.0
        while rclpy.ok() and not future.done() and time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
        if not future.done():
            raise RuntimeError('导航激活未在 45 秒内完成，退出导航栈；请检查生命周期日志。')
        response = future.result()
        if response is None or not response.success:
            raise RuntimeError('导航生命周期管理器未能激活全部节点。')
        node.get_logger().info('导航节点已激活；速度输出保持锁定，等待明确的导航任务。')
        return 0
    except (Exception, KeyboardInterrupt) as exc:
        print(f'导航激活失败：{exc or "已中断"}', file=sys.stderr, flush=True)
        return 1
    finally:
        if future is not None and not future.done():
            client.remove_pending_request(future)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    raise SystemExit(main())

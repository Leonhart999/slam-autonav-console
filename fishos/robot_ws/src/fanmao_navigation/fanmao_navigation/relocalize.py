"""Request AMCL global localization without commanding robot motion.

A successful service call is NOT evidence of localization convergence.
Run with navigation and teleoperation stopped, then verify the pose in RViz.
"""
import argparse
import math
import time

import rclpy
from lifecycle_msgs.srv import GetState
from nav_msgs.msg import OccupancyGrid, Odometry
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from rclpy.time import Time
from sensor_msgs.msg import LaserScan
from std_srvs.srv import Empty
from tf2_ros import Buffer, TransformException, TransformListener


def wait_for(node, condition, timeout, message):
    deadline = time.monotonic() + timeout
    while rclpy.ok() and time.monotonic() < deadline:
        rclpy.spin_once(node, timeout_sec=0.05)
        if condition():
            return
    raise RuntimeError(message)


def require_no_control(node):
    if any(name in {'controller_server', 'planner_server', 'bt_navigator', 'behavior_server',
                    'lifecycle_manager_navigation', 'fishos_velocity_guard',
                    'cartographer_node', 'slam_toolbox'}
           for name in node.get_node_names()):
        raise RuntimeError('请先退出导航和建图进程，只保留 Agent、雷达及固定地图定位。')
    if any(node.get_publishers_info_by_topic(topic)
           for topic in ('/cmd_vel', '/fishos/cmd_vel_nav')):
        raise RuntimeError('检测到速度发布者；请退出导航和键盘遥控，停稳后再尝试全局重定位。')


def call(node, service_type, name, timeout, before_request=None):
    client = node.create_client(service_type, name)
    try:
        if not client.wait_for_service(timeout_sec=timeout):
            raise RuntimeError(f'未找到服务 {name}，请先启动固定地图定位。')
        if before_request is not None:
            before_request()
        future = client.call_async(service_type.Request())
        wait_for(node, future.done, timeout, f'服务 {name} 等待超时，请检查定位日志。')
        result = future.result()
        if result is None:
            raise RuntimeError(f'服务 {name} 未返回结果。')
        return result
    finally:
        node.destroy_client(client)


def main():
    parser = argparse.ArgumentParser(
        description='在已加载地图的全部可用位置重新分布 AMCL 粒子。只请求定位，不驱动小车；结果须在 RViz 人工核对。')
    parser.add_argument('--timeout', type=float, default=15.0, help='每项检查的超时秒数，默认 15')
    parser.add_argument('--wait-active', action='store_true',
                        help='启动时等待地图和 AMCL 激活；超时后保留手动定位方式')
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error('--timeout 必须为正数')
    rclpy.init()
    node = rclpy.create_node('fishos_relocalize')
    received = {}
    tf_buffer = Buffer()
    listener = TransformListener(tf_buffer, node)
    map_qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)

    def receive(key, msg):
        received[key] = (msg, time.monotonic())

    node.create_subscription(OccupancyGrid, '/map', lambda m: receive('map', m), map_qos)
    node.create_subscription(LaserScan, '/scan', lambda m: receive('scan', m), qos_profile_sensor_data)
    node.create_subscription(Odometry, '/odom', lambda m: receive('odom', m), qos_profile_sensor_data)
    reset_attempted = False
    try:
        for name in ('map_server', 'amcl'):
            deadline = time.monotonic() + args.timeout
            while True:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise RuntimeError(f'{name} 激活等待超时，请检查定位终端日志。')
                if call(node, GetState, f'/{name}/get_state', remaining).current_state.id == 3:
                    break
                if not args.wait_active:
                    raise RuntimeError(f'{name} 尚未激活，请检查定位终端日志。')
                rclpy.spin_once(node, timeout_sec=0.1)
        require_no_control(node)
        wait_for(node, lambda: 'map' in received, args.timeout, '未收到地图，请检查 map_server。')
        grid = received['map'][0]
        if (grid.header.frame_id != 'map' or grid.info.width * grid.info.height != len(grid.data)
                or not math.isfinite(grid.info.resolution) or grid.info.resolution <= 0
                or not any(cell == 0 for cell in grid.data)):
            raise RuntimeError('当前地图无效或没有可用空闲位置，不能全局重定位。')

        quiet_since = None

        def stationary_and_ready():
            nonlocal quiet_since
            now = time.monotonic()
            ros_now = node.get_clock().now().nanoseconds / 1e9
            ready = True
            for key in ('scan', 'odom'):
                if key not in received:
                    ready = False
                    continue
                msg, arrival = received[key]
                age = ros_now - (msg.header.stamp.sec + msg.header.stamp.nanosec / 1e9)
                if not (0 <= age < 0.6 and now - arrival < 0.6):
                    ready = False
            if ready:
                scan = received['scan'][0]
                twist = received['odom'][0].twist.twist
                speeds = (twist.linear.x, twist.linear.y, twist.angular.z)
                ready = (all(math.isfinite(v) for v in speeds)
                         and math.hypot(*speeds[:2]) < 0.01 and abs(speeds[2]) < 0.02
                         and any(math.isfinite(r) and scan.range_min <= r <= scan.range_max
                                 for r in scan.ranges)
                         and bool(scan.header.frame_id))
                # The newest scan can arrive just before its odometry TF. Check
                # a fresh available TF; AMCL queues scans for exact-time lookup.
                if ready:
                    try:
                        transform = tf_buffer.lookup_transform('odom', scan.header.frame_id, Time())
                        stamp = transform.header.stamp
                        ready = 0 <= ros_now - (stamp.sec + stamp.nanosec / 1e9) < 0.6
                    except TransformException:
                        ready = False
            if not ready:
                quiet_since = None
                return False
            if quiet_since is None:
                quiet_since = now
            return now - quiet_since >= 1.0

        wait_for(node, stationary_and_ready, args.timeout,
                 '未就绪：请停稳小车，检查 /scan、/odom 持续更新且雷达至 odom 的 TF 正常。')
        def before_reset():
            nonlocal reset_attempted
            require_no_control(node)
            if not stationary_and_ready():
                raise RuntimeError('重置前检查未通过：请停稳小车并确认传感器及 TF 持续更新。')
            reset_attempted = True

        call(node, Empty, '/reinitialize_global_localization', args.timeout, before_reset)
        print('已请求全局重定位，原有位置估计已重置。小车不会自动运动。', flush=True)
        call(node, Empty, '/request_nomotion_update', args.timeout)
        print('已请求使用下一帧激光更新。请求成功不代表定位成功。\n'
              '请在 RViz 核对实际位置、朝向及激光与墙壁的重合情况；确认后才能启动导航。\n'
              '若不能收敛，可用 2D Pose Estimate 指定当前大致位姿，或按手册低速遥控补充观测。')
    except (RuntimeError, ValueError) as exc:
        note = '重置可能已执行；请重新确认定位后再导航。\n' if reset_attempted else ''
        parser.exit(1, f'错误：{exc}\n{note}')
    except KeyboardInterrupt:
        parser.exit(130, '已中断请求；若重置服务已经执行，请重新核对定位后再导航。\n')
    finally:
        del listener
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

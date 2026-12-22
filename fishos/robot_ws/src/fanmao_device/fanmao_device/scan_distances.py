#!/usr/bin/env python3
"""Display live LaserScan distances in the terminal and as RViz markers."""
import argparse
import math
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Hit:
    distance: float
    angle: float

    @property
    def x(self):
        return self.distance * math.cos(self.angle)

    @property
    def y(self):
        return self.distance * math.sin(self.angle)


def summarize(ranges, angle_min, angle_increment, range_min, range_max,
              half_angle=5.0, front_extent=None):
    """Use valid returns only; sectors are relative to the scan frame, not the screen."""
    if not all(math.isfinite(v) for v in (angle_min, angle_increment, range_min, range_max)):
        raise ValueError('Non-finite LaserScan metadata')
    if angle_increment == 0 or range_min < 0 or range_max < range_min:
        raise ValueError('Invalid LaserScan metadata')
    hits = [Hit(float(r), angle_min + i * angle_increment)
            for i, r in enumerate(ranges)
            if math.isfinite(r) and r > 0 and range_min <= r <= range_max]
    result = {'Nearest': min(hits, key=lambda h: h.distance, default=None)}
    front = []
    for name, center in [('Front', 0), ('Left', 90), ('Right', -90), ('Back', 180)]:
        sector = [h for h in hits if abs((math.degrees(h.angle) - center + 180) % 360 - 180)
                  <= half_angle + 1e-9]
        result[name] = min(sector, key=lambda h: h.distance, default=None)
        if name == 'Front':
            front = sector
    gap = min((h.x for h in front), default=None)
    return result, gap - front_extent if gap is not None and front_extent is not None else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--half-angle', type=float, default=5.0,
                        help='Half width of each direction sector in degrees (default: 5)')
    parser.add_argument('--front-extent', type=float,
                        help='Measured distance in metres from lidar to front bumper along +X')
    args = parser.parse_args()
    if not math.isfinite(args.half_angle) or not 0 < args.half_angle <= 45:
        parser.error('--half-angle must be in (0, 45] degrees')
    if args.front_extent is not None and (not math.isfinite(args.front_extent) or args.front_extent < 0):
        parser.error('--front-extent must be a finite nonnegative distance in metres')

    import rclpy
    from rclpy.executors import ExternalShutdownException
    from rclpy.node import Node
    from rclpy.qos import qos_profile_sensor_data
    from geometry_msgs.msg import Point, PointStamped
    from sensor_msgs.msg import LaserScan
    from visualization_msgs.msg import Marker, MarkerArray

    class DistanceDisplay(Node):
        def __init__(self):
            super().__init__('fishos_scan_distances')
            self.scan = None
            self.received = 0.0
            self.picked = None
            self.last_print = 0.0
            self.publisher = self.create_publisher(MarkerArray, '/fishos/lidar_distances', 10)
            self.create_subscription(LaserScan, '/scan', self.on_scan, qos_profile_sensor_data)
            self.create_subscription(PointStamped, '/clicked_point', self.on_pick, 10)
            self.create_timer(0.5, self.update)
            print('距离单位 m；从雷达中心计算。Front/Left/Right/Back = 雷达坐标系前/左/右/后。', flush=True)
            print(f'每个方向取 ±{args.half_angle:g}° 内最近有效点；无回波不等于没有障碍物。', flush=True)

        def on_scan(self, msg):
            self.scan = msg
            self.received = time.monotonic()

        def on_pick(self, msg):
            if self.scan is None or msg.header.frame_id != self.scan.header.frame_id:
                self.get_logger().warning('点选坐标系必须与 /scan 一致；请使用 laser_frame 单雷达视图。')
                return
            if not all(math.isfinite(v) for v in (msg.point.x, msg.point.y, msg.point.z)):
                return
            self.picked = (msg.point, time.monotonic())
            print(f'点选快照：距雷达中心 {math.hypot(msg.point.x, msg.point.y):.3f} m '
                  f'(X={msg.point.x:.3f}, Y={msg.point.y:.3f})', flush=True)

        def marker(self, mid, kind):
            m = Marker()
            m.header.frame_id = self.scan.header.frame_id if self.scan else 'laser_frame'
            m.ns = 'fishos_distances'
            m.id = mid
            m.type = kind
            m.pose.orientation.w = 1.0
            m.color.r, m.color.g, m.color.b, m.color.a = 1.0, 1.0, 0.2, 1.0
            m.lifetime.sec = 1
            m.lifetime.nanosec = 500000000
            return m

        def text(self, mid, value, x, y):
            m = self.marker(mid, Marker.TEXT_VIEW_FACING)
            m.text = value
            m.scale.z = 0.10
            m.pose.position.x, m.pose.position.y, m.pose.position.z = x, y, 0.08
            return m

        def line(self, mid, x, y):
            m = self.marker(mid, Marker.LINE_LIST)
            m.scale.x = 0.012
            m.points = [Point(), Point(x=float(x), y=float(y), z=0.0)]
            return m

        def update(self):
            now = time.monotonic()
            clear = self.marker(0, Marker.TEXT_VIEW_FACING)
            clear.action = Marker.DELETEALL
            markers = [clear]
            stale = self.scan is None or now - self.received > 2.0
            if not stale:
                stamp = self.scan.header.stamp.sec + self.scan.header.stamp.nanosec / 1e9
                age = self.get_clock().now().nanoseconds / 1e9 - stamp
                stale = not self.scan.header.frame_id or age > 2.0 or age < -2.0
            if stale:
                status = 'NO FRESH SCAN (waiting / stale > 2s)'
                markers.append(self.text(1, status, 0.0, 0.8))
            else:
                try:
                    s = self.scan
                    values, gap = summarize(s.ranges, s.angle_min, s.angle_increment,
                                            s.range_min, s.range_max, args.half_angle, args.front_extent)
                except ValueError as exc:
                    status = f'INVALID SCAN: {exc}'
                    markers.append(self.text(1, status, 0.0, 0.8))
                else:
                    rows = [f'{name}: {hit.distance:.3f} m' if hit else f'{name}: no return'
                            for name, hit in values.items()]
                    if args.front_extent is not None:
                        rows.append(f'Front-X gap: {gap:.3f} m' if gap is not None else 'Front-X gap: no return')
                    status = ' | '.join(rows)
                    markers.append(self.text(1, '\n'.join(rows), 0.0, 1.8))
                    for mid, hit in enumerate(values.values(), 10):
                        if hit:
                            markers.append(self.line(mid, hit.x, hit.y))
                    markers.append(self.text(2, 'LIDAR (0,0)', 0.0, -0.15))
                    if self.picked and now - self.picked[1] < 3.0:
                        point = self.picked[0]
                        markers.append(self.line(20, point.x, point.y))
                        markers.append(self.text(21, f'Picked snapshot: {math.hypot(point.x, point.y):.3f} m',
                                                 point.x, point.y + 0.15))
            self.publisher.publish(MarkerArray(markers=markers))
            if now - self.last_print >= 1.0:
                print(status, flush=True)
                self.last_print = now

    rclpy.init(args=[])
    node = DistanceDisplay()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()

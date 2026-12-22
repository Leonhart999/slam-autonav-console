"""Publish the static lawn map and controllable dynamic obstacles."""

from mower_interfaces.msg import DynamicObstacle, DynamicObstacleArray
from mower_interfaces.srv import ManageObstacle
from nav_msgs.msg import OccupancyGrid
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from std_srvs.srv import Trigger

from .world_model import (
    Bounds,
    Obstacle,
    ObstacleStore,
    build_occupancy_grid,
)


class NavigationWorldNode(Node):
    """Own deterministic obstacle state shared by sensors and displays."""

    def __init__(self):
        super().__init__('mower_navigation_world')
        self._declare_parameters()
        self.frame_id = str(self.get_parameter('frame_id').value)
        self.bounds = Bounds(
            float(self.get_parameter('min_x').value),
            float(self.get_parameter('min_y').value),
            float(self.get_parameter('max_x').value),
            float(self.get_parameter('max_y').value),
        )
        self.store = ObstacleStore(
            self.bounds,
            int(self.get_parameter('maximum_obstacles').value),
        )
        self.update_rate = float(
            self.get_parameter('obstacle_update_rate_hz').value
        )
        if self.update_rate <= 0.0:
            raise ValueError('obstacle update rate must be positive')
        self.last_update = self.get_clock().now()

        latched_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.map_pub = self.create_publisher(
            OccupancyGrid, '/map', latched_qos
        )
        self.obstacle_pub = self.create_publisher(
            DynamicObstacleArray,
            '/mower/dynamic_obstacles',
            latched_qos,
        )
        self.create_service(
            ManageObstacle,
            '/mower/obstacles/manage',
            self._manage_obstacle,
        )
        self.create_service(
            Trigger, '/mower/obstacles/reset', self._reset_obstacles
        )
        self.create_timer(1.0 / self.update_rate, self._update)
        self._publish_map()
        self._publish_obstacles()
        self.get_logger().info(
            'Navigation lawn map and dynamic obstacle manager ready'
        )

    def _declare_parameters(self):
        defaults = {
            'frame_id': 'map',
            'min_x': -4.0,
            'min_y': -3.0,
            'max_x': 4.0,
            'max_y': 3.0,
            'map_resolution': 0.05,
            'exclusion_xs': [1.2],
            'exclusion_ys': [0.8],
            'exclusion_radii': [0.65],
            'exclusion_clearance': 0.30,
            'obstacle_update_rate_hz': 10.0,
            'maximum_obstacles': 32,
        }
        for name, value in defaults.items():
            self.declare_parameter(name, value)

    def _exclusions(self):
        xs = tuple(float(value) for value in self.get_parameter(
            'exclusion_xs'
        ).value)
        ys = tuple(float(value) for value in self.get_parameter(
            'exclusion_ys'
        ).value)
        radii = tuple(float(value) for value in self.get_parameter(
            'exclusion_radii'
        ).value)
        if not xs or len(xs) != len(ys) or len(xs) != len(radii):
            raise ValueError('exclusion arrays must have equal length')
        clearance = float(
            self.get_parameter('exclusion_clearance').value
        )
        return tuple(
            (x, y, radius + clearance)
            for x, y, radius in zip(xs, ys, radii)
        )

    def _publish_map(self):
        resolution = float(self.get_parameter('map_resolution').value)
        width, height, data = build_occupancy_grid(
            self.bounds, resolution, self._exclusions()
        )
        message = OccupancyGrid()
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = self.frame_id
        message.info.map_load_time = message.header.stamp
        message.info.resolution = resolution
        message.info.width = width
        message.info.height = height
        message.info.origin.position.x = self.bounds.min_x
        message.info.origin.position.y = self.bounds.min_y
        message.info.origin.orientation.w = 1.0
        message.data = list(data)
        self.map_pub.publish(message)

    def _update(self):
        now = self.get_clock().now()
        seconds = max(
            0.0, (now - self.last_update).nanoseconds / 1.0e9
        )
        self.last_update = now
        self.store.step(seconds)
        self._publish_obstacles()

    def _publish_obstacles(self):
        message = DynamicObstacleArray()
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = self.frame_id
        for item in self.store.obstacles:
            obstacle = DynamicObstacle()
            obstacle.obstacle_id = item.obstacle_id
            obstacle.x = item.x
            obstacle.y = item.y
            obstacle.radius = item.radius
            obstacle.velocity_x = item.velocity_x
            obstacle.velocity_y = item.velocity_y
            obstacle.active = True
            message.obstacles.append(obstacle)
        self.obstacle_pub.publish(message)

    def _manage_obstacle(self, request, response):
        command = request.command.strip().lower()
        try:
            if command in {'spawn', 'move'}:
                obstacle = Obstacle(
                    request.obstacle_id.strip(),
                    float(request.x),
                    float(request.y),
                    float(request.radius),
                    float(request.velocity_x),
                    float(request.velocity_y),
                )
                if command == 'spawn':
                    self.store.spawn(obstacle)
                else:
                    self.store.move(obstacle)
            elif command == 'remove':
                self.store.remove(request.obstacle_id.strip())
            elif command == 'reset':
                self.store.reset()
            else:
                raise ValueError(
                    'supported commands: spawn, move, remove, reset'
                )
        except ValueError as error:
            response.success = False
            response.message = str(error)
            return response
        self._publish_obstacles()
        response.success = True
        response.message = (
            f'obstacle command {command} applied; '
            f'active={len(self.store.obstacles)}'
        )
        return response

    def _reset_obstacles(self, request, response):
        del request
        count = self.store.reset()
        self._publish_obstacles()
        response.success = True
        response.message = f'removed {count} dynamic obstacles'
        return response


def main(args=None):
    rclpy.init(args=args)
    node = NavigationWorldNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()

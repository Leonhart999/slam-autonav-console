"""ROS controller for branded, checkpoint-based training sessions."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
import yaml
from warehouse_robot_interfaces.msg import TrainingStatus
from warehouse_robot_interfaces.srv import ControlTraining

from warehouse_robot_metrics.training_model import (
    EVALUATING,
    FAILED,
    IDLE,
    PASSED,
    PREPARING,
    RUNNING,
    TrainingSession,
    load_experiments,
)


STATE_LABELS = {
    IDLE: 'IDLE',
    PREPARING: 'PREPARING',
    RUNNING: 'RUNNING',
    EVALUATING: 'EVALUATING',
    PASSED: 'PASSED',
    FAILED: 'FAILED',
}


class TrainingNode(Node):
    """Expose experiments through a stable Service and status Topic."""

    def __init__(self):
        super().__init__('warehouse_training')
        share = Path(get_package_share_directory('warehouse_robot_metrics'))
        default_experiments = share / 'training' / 'experiments'
        default_rubric = share / 'training' / 'rubric.yaml'
        self.declare_parameter('experiment_directory', str(default_experiments))
        self.declare_parameter(
            'output_directory', '/tmp/warehouse_robot_training_results'
        )
        self.declare_parameter('rubric_file', str(default_rubric))
        rubric = yaml.safe_load(
            Path(str(self.get_parameter('rubric_file').value)).read_text(
                encoding='utf-8'
            )
        )
        experiments = load_experiments(
            str(self.get_parameter('experiment_directory').value)
        )
        self.session = TrainingSession(
            experiments, pass_score=float(rubric.get('pass_score', 80))
        )
        self.student_id = ''
        self.class_batch = ''
        qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.publisher = self.create_publisher(
            TrainingStatus, '/warehouse/training_status', qos
        )
        self.service = self.create_service(
            ControlTraining,
            '/warehouse/control_training',
            self.control,
        )
        self.timer = self.create_timer(1.0, self.publish_status)
        self.publish_status()
        names = ', '.join(sorted(experiments))
        self.get_logger().info(f'Training controller ready: {names}')

    def control(self, request, response):
        try:
            if request.command == ControlTraining.Request.START:
                self.session.start(request.experiment_id)
                self.student_id = request.student_id.strip()
                self.class_batch = request.class_batch.strip()
                message = f'experiment {request.experiment_id} started'
            elif request.command == ControlTraining.Request.COMPLETE_STEP:
                self.session.complete_step(request.evidence_json)
                message = 'checkpoint evidence accepted'
            elif request.command == ControlTraining.Request.EVALUATE:
                output = request.output_dir or str(
                    self.get_parameter('output_directory').value
                )
                self.session.evaluate(
                    output,
                    metadata={
                        'student_id': self.student_id,
                        'class_batch': self.class_batch,
                        'software_version': '0.5.0',
                        'configuration_id': 'warehouse-nav2-v0.5.0',
                    },
                )
                message = f'training score: {self.session.score:.1f}'
            elif request.command == ControlTraining.Request.RESET:
                self.session.reset()
                self.student_id = ''
                self.class_batch = ''
                message = 'training session reset'
            else:
                raise ValueError(f'unsupported command: {request.command}')
            response.accepted = True
            response.message = message
        except (OSError, ValueError) as error:
            response.accepted = False
            response.message = str(error)
        response.state = self.session.state
        response.score = float(self.session.score)
        response.result_path = self.session.result_path
        self.publish_status()
        return response

    def publish_status(self):
        message = TrainingStatus()
        experiment = self.session.experiment
        message.experiment_id = experiment.experiment_id if experiment else ''
        message.experiment_name = experiment.name if experiment else ''
        message.state = self.session.state
        message.state_label = STATE_LABELS[self.session.state]
        message.current_step = self.session.current_step
        message.progress = float(self.session.progress)
        message.score = float(self.session.score)
        message.result_path = self.session.result_path
        message.stamp = self.get_clock().now().to_msg()
        self.publisher.publish(message)


def main(args=None):
    rclpy.init(args=args)
    node = TrainingNode()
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

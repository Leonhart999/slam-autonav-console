"""Qt operator panel for mission, safety and fault classroom exercises."""

import json
import math
import os
import queue
import shlex
import threading

from ament_index_python.packages import (
    PackageNotFoundError,
    get_package_share_directory,
)
from diagnostic_msgs.msg import DiagnosticArray
from geometry_msgs.msg import (
    Pose,
    Pose2D,
    PoseArray,
    PoseWithCovarianceStamped,
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon, QPixmap
from PyQt5.QtWidgets import (
    QApplication,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)
import rclpy
from rclpy.action import ActionClient
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import BatteryState
from std_msgs.msg import Bool, String
from std_srvs.srv import SetBool, Trigger
from warehouse_robot_interfaces.action import ExecuteMission
from warehouse_robot_interfaces.msg import (
    FaultState,
    HardwareStatus,
    LocalizationStatus,
    MissionStatus,
    RecoveryStatus,
    SafetyStatus,
    SystemMetrics,
    TrainingStatus,
    TransportFaultStatus,
)
from warehouse_robot_interfaces.srv import (
    ApplyFault,
    ApplyTransportFault,
    CaptureConfiguration,
    ClearFault,
    ClearTransportFault,
    ControlMission,
    ControlTraining,
    ResetSafety,
    SetScenario,
)

from .warehouse_layout import (
    DEFAULT_MISSION,
    MISSION_PRESETS,
    PRODUCT_BRAND,
    PRODUCT_NAME,
    SCENARIO_LABELS,
)


FAULTS = {
    '前方障碍': ('front_obstacle', 0.45),
    '低电量': ('battery_low', 0.10),
    'IMU 漂移': ('imu_drift', 0.30),
    '里程计跳变': ('odom_jump', 0.80),
    '雷达断流': ('scan_dropout', 0.0),
}

MISSION_LABELS = {
    '跨区搬运：拣选位 → 发货区': 'cross_zone',
    '入库搬运：收货区 → 缓存区': 'receiving_to_buffer',
    '巷道转运：西侧 → 东侧': 'aisle_transfer',
}

SCENARIOS = {label: name for name, label in SCENARIO_LABELS.items()}

TRAINING_EXPERIMENTS = {
    'AMCL 定位健康与重定位': 'EXP-LOC-001',
    '任务暂停、恢复与取消': 'EXP-MSN-002',
    '传感器断流与安全复位': 'EXP-SAF-003',
    '硬件 Profile 与驱动健康': 'EXP-HWA-004',
    '通信故障与安全响应': 'EXP-NET-005',
    '导航恢复与受控失败': 'EXP-NAV-006',
}

TRANSPORT_FAULTS = {
    '激光固定延迟': ('scan', 'delay', 0.8),
    '激光时延抖动': ('scan', 'jitter', 0.8),
    '激光比例丢包': ('scan', 'drop', 0.5),
    '激光连续断流': ('scan', 'burst_drop', 1.0),
    '激光消息乱序': ('scan', 'reorder', 0.25),
    '激光消息冻结': ('scan', 'freeze', 0.0),
    '激光 NaN': ('scan', 'invalid_value', 0.0),
    '里程计旧时间戳': ('odom', 'past_stamp', 2.0),
    '电池异常值': ('battery', 'invalid_value', 0.0),
}


def ros2_service_call_command(service_name, service_type, request_fields):
    """Build a copyable ros2 service call command for the operation log."""
    request_yaml = json.dumps(request_fields, ensure_ascii=False)
    return (
        f'ros2 service call {service_name} {service_type} '
        f'{shlex.quote(request_yaml)}'
    )


def ros2_action_send_goal_command(
    action_name, action_type, goal_fields, *, feedback=True
):
    """Build a copyable ros2 action send_goal command."""
    goal_yaml = json.dumps(goal_fields, ensure_ascii=False)
    feedback_option = ' --feedback' if feedback else ''
    return (
        f'ros2 action send_goal {action_name} {action_type} '
        f'{shlex.quote(goal_yaml)}{feedback_option}'
    )


def ros2_topic_pub_command(topic_name, message_type, message_fields):
    """Build a copyable one-shot ros2 topic pub command."""
    message_yaml = json.dumps(message_fields, ensure_ascii=False)
    return (
        f'ros2 topic pub --once {topic_name} {message_type} '
        f'{shlex.quote(message_yaml)}'
    )


def branding_logo_path():
    """Return the installed 凡猫 logo or its source-tree fallback."""
    package_roots = []
    try:
        package_roots.append(
            get_package_share_directory('warehouse_robot_visualization')
        )
    except PackageNotFoundError:
        pass
    package_roots.append(os.path.dirname(os.path.dirname(__file__)))
    for package_root in package_roots:
        candidate = os.path.join(
            package_root,
            'assets',
            'branding',
            'company_logo_transparent.png',
        )
        if os.path.isfile(candidate):
            return candidate
    return ''


class OperatorNode(Node):
    """ROS client facade whose state can be safely polled by Qt."""

    def __init__(self):
        super().__init__('warehouse_operator_panel')
        self.lock = threading.Lock()
        self.events = queue.Queue()
        self.state = {
            'mission': '等待系统状态',
            'mission_id': '—',
            'mission_error': '—',
            'battery': 0.0,
            'estop': False,
            'bumper': False,
            'fault': '无',
            'safety': '等待诊断',
            'progress': 0.0,
            'dynamic_obstacle': False,
            'scenario': 'normal_operation',
            'localization': '等待定位',
            'training': 'IDLE',
            'hardware': '等待硬件状态',
            'transport_fault': '无',
            'recovery': 'IDLE',
            'system_metrics': '等待指标',
        }

        fault_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.create_subscription(
            String, '/warehouse/mission_state', self._mission_callback, 10
        )
        self.create_subscription(
            MissionStatus,
            '/warehouse/mission_status',
            self._mission_status_callback,
            fault_qos,
        )
        self.create_subscription(
            LocalizationStatus,
            '/warehouse/localization_status',
            self._localization_callback,
            fault_qos,
        )
        self.create_subscription(
            SafetyStatus,
            '/warehouse/safety_status',
            self._safety_status_callback,
            10,
        )
        self.create_subscription(
            TrainingStatus,
            '/warehouse/training_status',
            self._training_status_callback,
            fault_qos,
        )
        self.create_subscription(
            HardwareStatus,
            '/warehouse/hardware_status',
            self._hardware_status_callback,
            fault_qos,
        )
        self.create_subscription(
            TransportFaultStatus,
            '/warehouse/transport_fault_status',
            self._transport_fault_status_callback,
            fault_qos,
        )
        self.create_subscription(
            RecoveryStatus,
            '/warehouse/recovery_status',
            self._recovery_status_callback,
            fault_qos,
        )
        self.create_subscription(
            SystemMetrics,
            '/warehouse/system_metrics',
            self._system_metrics_callback,
            10,
        )
        self.create_subscription(
            BatteryState, '/battery_state', self._battery_callback, 10
        )
        self.create_subscription(
            Bool, '/emergency_stop', self._estop_callback, 10
        )
        self.create_subscription(Bool, '/bumper', self._bumper_callback, 10)
        self.create_subscription(
            Bool,
            '/simulation/dynamic_obstacle_enabled',
            self._dynamic_obstacle_callback,
            10,
        )
        self.create_subscription(
            FaultState,
            '/fault_injection/state',
            self._fault_callback,
            fault_qos,
        )
        self.create_subscription(
            String,
            '/simulation/scenario_state',
            self._scenario_callback,
            fault_qos,
        )
        self.create_subscription(
            DiagnosticArray, '/diagnostics', self._diagnostics_callback, 10
        )

        self.action_client = ActionClient(
            self, ExecuteMission, '/warehouse/execute_mission'
        )
        self.apply_fault_client = self.create_client(
            ApplyFault, '/fault_injector/apply'
        )
        self.clear_fault_client = self.create_client(
            ClearFault, '/fault_injector/clear'
        )
        self.estop_client = self.create_client(
            SetBool, '/simulation/set_emergency_stop'
        )
        self.bumper_client = self.create_client(
            SetBool, '/simulation/set_bumper'
        )
        self.dynamic_obstacle_client = self.create_client(
            SetBool, '/simulation/set_dynamic_obstacle'
        )
        self.scenario_client = self.create_client(
            SetScenario, '/simulation/set_scenario'
        )
        self.reset_client = self.create_client(ResetSafety, '/safety/reset')
        self.mission_control_client = self.create_client(
            ControlMission, '/warehouse/control_mission'
        )
        self.training_control_client = self.create_client(
            ControlTraining, '/warehouse/control_training'
        )
        self.localization_reset_client = self.create_client(
            Trigger, '/warehouse/localization/reset'
        )
        self.transport_fault_client = self.create_client(
            ApplyTransportFault, '/warehouse/transport_fault/apply'
        )
        self.transport_clear_client = self.create_client(
            ClearTransportFault, '/warehouse/transport_fault/clear'
        )
        self.capture_configuration_client = self.create_client(
            CaptureConfiguration, '/warehouse/configuration/capture'
        )
        self.initial_pose_pub = self.create_publisher(
            PoseWithCovarianceStamped, '/initialpose', fault_qos
        )
        self.mission_waypoint_pub = self.create_publisher(
            PoseArray, '/warehouse/mission_waypoints', fault_qos
        )

    def snapshot(self):
        with self.lock:
            return dict(self.state)

    def log(self, message):
        self.events.put(message)

    def _set_state(self, key, value):
        with self.lock:
            self.state[key] = value

    def _mission_callback(self, message):
        self._set_state('mission', message.data)

    def _mission_status_callback(self, message):
        self._set_state('mission', f'{message.state_label} / {message.stage}')
        self._set_state('mission_id', message.mission_id or '—')
        self._set_state('progress', float(message.progress))
        error = (
            f'{message.error_code}: {message.error_message}'
            if message.error_code
            else '—'
        )
        self._set_state('mission_error', error)

    def _localization_callback(self, message):
        self._set_state(
            'localization',
            f'{message.state_label} / {message.map_id or "未知地图"}',
        )

    def _safety_status_callback(self, message):
        self._set_state('safety', message.reason)

    def _training_status_callback(self, message):
        label = message.experiment_name or '未选择实验'
        self._set_state(
            'training',
            f'{message.state_label} / {label} / {message.progress:.0%}',
        )

    def _hardware_status_callback(self, message):
        health = '就绪' if message.ready else f'不可用：{message.error_code}'
        self._set_state(
            'hardware',
            f'{message.mode_label} / {message.profile_name} / {health}',
        )

    def _transport_fault_status_callback(self, message):
        if not message.active:
            value = (
                '无（上次丢弃 '
                f'{message.dropped_count} / 接收 {message.received_count}）'
            )
        else:
            value = (
                f'{message.target}:{message.fault_type} / '
                f'剩余 {message.remaining_sec:.1f}s / '
                f'丢弃 {message.dropped_count}'
            )
        self._set_state('transport_fault', value)

    def _recovery_status_callback(self, message):
        detail = message.strategy or '无恢复动作'
        if message.stage:
            detail += f' / {message.stage}'
        if message.attempt:
            detail += f' / {message.attempt}/{message.maximum_attempts}'
        self._set_state('recovery', f'{message.state_label} / {detail}')

    def _system_metrics_callback(self, message):
        self._set_state(
            'system_metrics',
            f'{message.resident_memory_mib:.1f} MiB / '
            f'CPU {message.process_cpu_sec:.1f}s',
        )

    def _battery_callback(self, message):
        self._set_state('battery', float(message.percentage))

    def _estop_callback(self, message):
        self._set_state('estop', bool(message.data))

    def _bumper_callback(self, message):
        self._set_state('bumper', bool(message.data))

    def _dynamic_obstacle_callback(self, message):
        self._set_state('dynamic_obstacle', bool(message.data))

    def _scenario_callback(self, message):
        self._set_state('scenario', message.data)

    def _fault_callback(self, message):
        value = message.fault_type if message.active else '无'
        self._set_state('fault', value)

    def _diagnostics_callback(self, message):
        for status in message.status:
            if status.name == 'warehouse_robot/safety_supervisor':
                self._set_state('safety', status.message)
                break

    def send_mission(self, pickup, dropoff, charger):
        self.publish_mission_waypoints(pickup, dropoff, charger)
        goal_fields = {
            'pickup': {
                'x': float(pickup[0]),
                'y': float(pickup[1]),
                'theta': float(pickup[2]),
            },
            'dropoff': {
                'x': float(dropoff[0]),
                'y': float(dropoff[1]),
                'theta': float(dropoff[2]),
            },
            'charger': {
                'x': float(charger[0]),
                'y': float(charger[1]),
                'theta': float(charger[2]),
            },
        }
        self._log_ros_command(
            ros2_action_send_goal_command(
                '/warehouse/execute_mission',
                'warehouse_robot_interfaces/action/ExecuteMission',
                goal_fields,
            )
        )
        if not self.action_client.wait_for_server(timeout_sec=0.3):
            self.log('任务服务器尚未就绪')
            return
        goal = ExecuteMission.Goal()
        goal.pickup = Pose2D(x=pickup[0], y=pickup[1], theta=pickup[2])
        goal.dropoff = Pose2D(x=dropoff[0], y=dropoff[1], theta=dropoff[2])
        goal.charger = Pose2D(x=charger[0], y=charger[1], theta=charger[2])
        self.log('正在下发搬运任务……')
        future = self.action_client.send_goal_async(
            goal, feedback_callback=self._mission_feedback
        )
        future.add_done_callback(self._goal_response)

    def publish_mission_waypoints(self, pickup, dropoff, charger):
        message = PoseArray()
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = 'map'
        for x, y, yaw in (pickup, dropoff, charger):
            pose = Pose()
            pose.position.x = float(x)
            pose.position.y = float(y)
            pose.orientation.z = math.sin(float(yaw) / 2.0)
            pose.orientation.w = math.cos(float(yaw) / 2.0)
            message.poses.append(pose)
        self.mission_waypoint_pub.publish(message)

    def _goal_response(self, future):
        try:
            handle = future.result()
            if not handle.accepted:
                self.log('任务被拒绝，请检查电量或当前任务状态')
                return
            self.log('任务已接受')
            handle.get_result_async().add_done_callback(self._mission_result)
        except Exception as error:  # pragma: no cover - ROS transport failure
            self.log(f'任务下发失败：{error}')

    def _mission_feedback(self, feedback_message):
        feedback = feedback_message.feedback
        self._set_state('progress', float(feedback.progress))

    def _mission_result(self, future):
        try:
            result = future.result().result
            self._set_state('progress', 1.0 if result.success else 0.0)
            self.log(
                f'任务结束：{result.final_state}；{result.message}'
            )
        except Exception as error:  # pragma: no cover - ROS transport failure
            self.log(f'读取任务结果失败：{error}')

    def apply_fault(self, fault_type, value, duration):
        request = ApplyFault.Request(
            fault_type=fault_type,
            value=float(value),
            duration_sec=float(duration),
        )
        self._call_service(
            self.apply_fault_client,
            request,
            '注入故障',
            '/fault_injector/apply',
            'warehouse_robot_interfaces/srv/ApplyFault',
            {
                'fault_type': request.fault_type,
                'value': request.value,
                'duration_sec': request.duration_sec,
            },
        )

    def clear_fault(self):
        self._call_service(
            self.clear_fault_client,
            ClearFault.Request(),
            '清除故障',
            '/fault_injector/clear',
            'warehouse_robot_interfaces/srv/ClearFault',
            {},
        )

    def set_estop(self, active):
        label = '触发急停' if active else '释放急停输入'
        self._call_service(
            self.estop_client,
            SetBool.Request(data=active),
            label,
            '/simulation/set_emergency_stop',
            'std_srvs/srv/SetBool',
            {'data': bool(active)},
        )

    def set_bumper(self, active):
        label = '按下碰撞条' if active else '释放碰撞条'
        self._call_service(
            self.bumper_client,
            SetBool.Request(data=active),
            label,
            '/simulation/set_bumper',
            'std_srvs/srv/SetBool',
            {'data': bool(active)},
        )

    def set_dynamic_obstacle(self, active):
        label = '启动场景角色' if active else '暂停场景角色'
        self._call_service(
            self.dynamic_obstacle_client,
            SetBool.Request(data=active),
            label,
            '/simulation/set_dynamic_obstacle',
            'std_srvs/srv/SetBool',
            {'data': bool(active)},
        )

    def set_scenario(self, scenario_name):
        request = SetScenario.Request(scenario_name=scenario_name)
        self._call_service(
            self.scenario_client,
            request,
            f'切换场景为 {SCENARIO_LABELS.get(scenario_name, scenario_name)}',
            '/simulation/set_scenario',
            'warehouse_robot_interfaces/srv/SetScenario',
            {'scenario_name': request.scenario_name},
        )

    def reset_safety(self):
        self._call_service(
            self.reset_client,
            ResetSafety.Request(),
            '复位安全锁存',
            '/safety/reset',
            'warehouse_robot_interfaces/srv/ResetSafety',
            {},
        )

    def set_initial_pose(self, x, y, yaw):
        message = PoseWithCovarianceStamped()
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = 'map'
        message.pose.pose.position.x = float(x)
        message.pose.pose.position.y = float(y)
        message.pose.pose.orientation.z = math.sin(float(yaw) / 2.0)
        message.pose.pose.orientation.w = math.cos(float(yaw) / 2.0)
        message.pose.covariance[0] = 0.04
        message.pose.covariance[7] = 0.04
        message.pose.covariance[35] = 0.03
        self._log_ros_command(
            ros2_topic_pub_command(
                '/initialpose',
                'geometry_msgs/msg/PoseWithCovarianceStamped',
                {
                    'header': {'frame_id': 'map'},
                    'pose': {
                        'pose': {
                            'position': {
                                'x': message.pose.pose.position.x,
                                'y': message.pose.pose.position.y,
                                'z': 0.0,
                            },
                            'orientation': {
                                'x': 0.0,
                                'y': 0.0,
                                'z': message.pose.pose.orientation.z,
                                'w': message.pose.pose.orientation.w,
                            },
                        },
                        'covariance': list(message.pose.covariance),
                    },
                },
            )
        )
        self.initial_pose_pub.publish(message)
        self.log(
            '已发布初始位姿：'
            f'x={float(x):.3f}, y={float(y):.3f}, yaw={float(yaw):.3f}'
        )

    def reset_localization(self):
        self._call_service(
            self.localization_reset_client,
            Trigger.Request(),
            '按配置重定位',
            '/warehouse/localization/reset',
            'std_srvs/srv/Trigger',
            {},
        )

    def control_mission(self, command, label):
        mission_id = self.snapshot()['mission_id']
        if not mission_id or mission_id == '—':
            self.log(f'{label}失败：当前没有可控制的任务 ID')
            return
        request = ControlMission.Request(
            mission_id=mission_id,
            command=command,
        )
        self._call_service(
            self.mission_control_client,
            request,
            label,
            '/warehouse/control_mission',
            'warehouse_robot_interfaces/srv/ControlMission',
            {
                'mission_id': request.mission_id,
                'command': request.command,
            },
        )

    def control_training(self, command, experiment_id='', label='实训操作'):
        request = ControlTraining.Request(
            experiment_id=experiment_id,
            command=command,
            student_id='',
            class_batch='',
            evidence_json='{}',
            output_dir='',
        )
        self._call_service(
            self.training_control_client,
            request,
            label,
            '/warehouse/control_training',
            'warehouse_robot_interfaces/srv/ControlTraining',
            {
                'experiment_id': request.experiment_id,
                'command': request.command,
                'student_id': request.student_id,
                'class_batch': request.class_batch,
                'evidence_json': request.evidence_json,
                'output_dir': request.output_dir,
            },
        )

    def apply_transport_fault(
        self, target, fault_type, value, duration, seed
    ):
        request = ApplyTransportFault.Request(
            target=target,
            fault_type=fault_type,
            value=float(value),
            duration_sec=float(duration),
            seed=int(seed),
        )
        self._call_service(
            self.transport_fault_client,
            request,
            '注入通信故障',
            '/warehouse/transport_fault/apply',
            'warehouse_robot_interfaces/srv/ApplyTransportFault',
            {
                'target': request.target,
                'fault_type': request.fault_type,
                'value': request.value,
                'duration_sec': request.duration_sec,
                'seed': request.seed,
            },
        )

    def clear_transport_fault(self):
        self._call_service(
            self.transport_clear_client,
            ClearTransportFault.Request(),
            '清除通信故障',
            '/warehouse/transport_fault/clear',
            'warehouse_robot_interfaces/srv/ClearTransportFault',
            {},
        )

    def capture_configuration(self):
        request = CaptureConfiguration.Request(
            reason='operator_panel', output_dir=''
        )
        self._call_service(
            self.capture_configuration_client,
            request,
            '采集配置快照',
            '/warehouse/configuration/capture',
            'warehouse_robot_interfaces/srv/CaptureConfiguration',
            {
                'reason': request.reason,
                'output_dir': request.output_dir,
            },
        )

    def _log_ros_command(self, command):
        self.log(f'ROS 2 命令（可复制执行）：\n{command}')

    def _call_service(
        self,
        client,
        request,
        label,
        service_name,
        service_type,
        request_fields,
    ):
        self._log_ros_command(
            ros2_service_call_command(
                service_name,
                service_type,
                request_fields,
            )
        )
        if not client.wait_for_service(timeout_sec=0.3):
            self.log(f'{label}失败：服务尚未就绪')
            return
        future = client.call_async(request)
        future.add_done_callback(
            lambda completed: self._service_result(completed, label)
        )

    def _service_result(self, future, label):
        try:
            response = future.result()
            accepted = getattr(response, 'accepted', None)
            success = getattr(response, 'success', accepted)
            message = getattr(response, 'message', '')
            result_text = '成功' if success else '失败'
            self.log(f'{label}{result_text}：{message}')
        except Exception as error:  # pragma: no cover - ROS transport failure
            self.log(f'{label}调用异常：{error}')


class OperatorWindow(QMainWindow):
    """Chinese teaching console with large, unambiguous controls."""

    def __init__(self, node):
        super().__init__()
        self.node = node
        self.logo_path = branding_logo_path()
        self.setWindowTitle(f'{PRODUCT_BRAND}｜{PRODUCT_NAME}')
        if self.logo_path:
            self.setWindowIcon(QIcon(self.logo_path))
        self.setMinimumSize(700, 520)
        screen = QApplication.primaryScreen()
        if screen is None:
            self.resize(900, 740)
        else:
            available = screen.availableGeometry()
            self.resize(
                min(960, max(700, available.width() - 80)),
                min(820, max(520, available.height() - 80)),
            )
        self.setStyleSheet(self._style())

        central = QWidget()
        central.setObjectName('central')
        layout = QVBoxLayout(central)
        layout.setContentsMargins(10, 10, 10, 8)
        layout.setSpacing(8)
        layout.addWidget(self._header())

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.addTab(
            self._scrollable_page(
                self._status_group(),
                self._localization_group(),
                self._scenario_group(),
            ),
            '运行监控',
        )
        self.tabs.addTab(
            self._scrollable_page(
                self._mission_group(),
                self._safety_group(),
            ),
            '任务与安全',
        )
        self.tabs.addTab(
            self._scrollable_page(
                self._fault_group(),
                self._transport_fault_group(),
                self._training_group(),
            ),
            '故障与实训',
        )
        layout.addWidget(self.tabs, stretch=1)

        log_title = QLabel('操作日志')
        log_title.setObjectName('logTitle')
        layout.addWidget(log_title)
        self.event_log = QPlainTextEdit()
        self.event_log.setReadOnly(True)
        self.event_log.setMaximumBlockCount(200)
        self.event_log.setMinimumHeight(82)
        self.event_log.setMaximumHeight(116)
        self.event_log.setPlaceholderText('ROS 2 命令与执行结果将在这里显示')
        layout.addWidget(self.event_log)
        footer = QLabel(f'{PRODUCT_BRAND}｜机器人软件测试与自动化实训')
        footer.setObjectName('brandFooter')
        layout.addWidget(footer)
        self.setCentralWidget(central)
        self.preview_mission_waypoints()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(200)

    def _header(self):
        widget = QWidget()
        widget.setObjectName('brandHeader')
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(10, 6, 10, 6)
        logo = QLabel()
        logo.setObjectName('brandLogo')
        logo.setFixedSize(62, 62)
        logo.setAlignment(Qt.AlignCenter)
        logo.setToolTip(f'{PRODUCT_BRAND} Logo')
        if self.logo_path:
            pixmap = QPixmap(self.logo_path)
            logo.setPixmap(
                pixmap.scaled(
                    56,
                    56,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation,
                )
            )
        else:
            logo.setText('凡猫')
        text = QWidget()
        text_layout = QVBoxLayout(text)
        text_layout.setContentsMargins(4, 4, 0, 4)
        title = QLabel(f'{PRODUCT_BRAND} · {PRODUCT_NAME}')
        title.setObjectName('title')
        subtitle = QLabel('仓库班次、任务调度、动态交通、安全、故障注入与功能测试实训')
        subtitle.setObjectName('subtitle')
        text_layout.addWidget(title)
        text_layout.addWidget(subtitle)
        layout.addWidget(logo)
        layout.addWidget(text, stretch=1)
        return widget

    @staticmethod
    def _scrollable_page(*widgets):
        content = QWidget()
        content.setObjectName('tabPage')
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(6, 6, 6, 8)
        content_layout.setSpacing(8)
        for widget in widgets:
            content_layout.addWidget(widget)
        content_layout.addStretch(1)

        scroll = QScrollArea()
        scroll.setObjectName('tabScroll')
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setWidget(content)
        return scroll

    def _status_group(self):
        group = QGroupBox('实时状态')
        layout = QGridLayout(group)
        self.mission_label = QLabel('—')
        self.mission_id_label = QLabel('—')
        self.mission_error_label = QLabel('—')
        self.localization_label = QLabel('—')
        self.safety_label = QLabel('—')
        self.scenario_label = QLabel('—')
        self.fault_label = QLabel('—')
        self.obstacle_label = QLabel('—')
        self.training_label = QLabel('—')
        self.hardware_label = QLabel('—')
        self.transport_fault_label = QLabel('—')
        self.recovery_label = QLabel('—')
        self.system_metrics_label = QLabel('—')
        self.battery_bar = QProgressBar()
        self.battery_bar.setRange(0, 100)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        for row, (name, widget) in enumerate((
            ('任务阶段', self.mission_label),
            ('任务 ID', self.mission_id_label),
            ('定位状态', self.localization_label),
            ('运行模式', self.hardware_label),
            ('当前场景', self.scenario_label),
            ('安全状态', self.safety_label),
            ('任务错误', self.mission_error_label),
            ('当前故障', self.fault_label),
            ('通信故障', self.transport_fault_label),
            ('导航恢复', self.recovery_label),
            ('系统资源', self.system_metrics_label),
            ('动态障碍', self.obstacle_label),
            ('实训状态', self.training_label),
            ('机器人电量', self.battery_bar),
            ('任务进度', self.progress_bar),
        )):
            layout.addWidget(QLabel(name), row, 0)
            layout.addWidget(widget, row, 1)
        return group

    def _localization_group(self):
        group = QGroupBox('AMCL 初始位姿与重定位')
        layout = QGridLayout(group)
        layout.addWidget(QLabel('位置'), 0, 0)
        layout.addWidget(QLabel('X / m'), 0, 1)
        layout.addWidget(QLabel('Y / m'), 0, 2)
        layout.addWidget(QLabel('朝向 / rad'), 0, 3)
        layout.addWidget(QLabel('初始位姿'), 1, 0)
        self.initial_pose_inputs = []
        for column, value in enumerate((0.0, 0.0, 0.0), start=1):
            field = QDoubleSpinBox()
            field.setRange(-10.0, 10.0)
            field.setDecimals(3)
            field.setSingleStep(0.1)
            field.setValue(value)
            layout.addWidget(field, 1, column)
            self.initial_pose_inputs.append(field)
        publish_button = QPushButton('发布初始位姿')
        publish_button.setObjectName('primary')
        publish_button.clicked.connect(self.publish_initial_pose)
        reset_button = QPushButton('按默认配置重定位')
        reset_button.clicked.connect(self.node.reset_localization)
        layout.addWidget(publish_button, 2, 0, 1, 2)
        layout.addWidget(reset_button, 2, 2, 1, 2)
        return group

    def _scenario_group(self):
        group = QGroupBox('仓库班次场景')
        layout = QGridLayout(group)
        self.scenario_combo = QComboBox()
        self.scenario_combo.setObjectName('operationSelector')
        self.scenario_combo.addItems(SCENARIOS.keys())
        self.scenario_combo.setCurrentText(SCENARIO_LABELS['mixed_traffic'])

        apply_button = QPushButton('应用场景')
        apply_button.setObjectName('primary')
        apply_button.clicked.connect(self.apply_scenario)
        normal_button = QPushButton('恢复正常班次')
        normal_button.clicked.connect(
            lambda: self.node.set_scenario('normal_operation')
        )
        start_actors = QPushButton('启动场景角色')
        start_actors.clicked.connect(
            lambda: self.node.set_dynamic_obstacle(True)
        )
        stop_actors = QPushButton('暂停场景角色')
        stop_actors.clicked.connect(
            lambda: self.node.set_dynamic_obstacle(False)
        )

        layout.addWidget(QLabel('运行场景'), 0, 0)
        layout.addWidget(self.scenario_combo, 0, 1, 1, 3)
        layout.addWidget(apply_button, 1, 0)
        layout.addWidget(normal_button, 1, 1)
        layout.addWidget(start_actors, 1, 2)
        layout.addWidget(stop_actors, 1, 3)
        return group

    def _mission_group(self):
        group = QGroupBox('搬运任务')
        layout = QGridLayout(group)
        self.waypoint_inputs = []
        self.mission_preset_combo = QComboBox()
        self.mission_preset_combo.setObjectName('operationSelector')
        self.mission_preset_combo.addItems(MISSION_LABELS.keys())
        self.mission_preset_combo.currentTextChanged.connect(
            self._mission_preset_changed
        )
        layout.addWidget(QLabel('任务预设'), 0, 0)
        layout.addWidget(self.mission_preset_combo, 0, 1, 1, 3)
        layout.addWidget(QLabel('位置'), 1, 0)
        layout.addWidget(QLabel('X / m'), 1, 1)
        layout.addWidget(QLabel('Y / m'), 1, 2)
        layout.addWidget(QLabel('朝向 / rad'), 1, 3)
        defaults = (
            ('取货点', DEFAULT_MISSION['pickup']),
            ('投递点', DEFAULT_MISSION['dropoff']),
            ('充电区', DEFAULT_MISSION['charger']),
        )
        for row, (name, values) in enumerate(defaults, start=2):
            layout.addWidget(QLabel(name), row, 0)
            fields = []
            for column, value in enumerate(values, start=1):
                field = QDoubleSpinBox()
                field.setRange(-10.0, 10.0)
                field.setDecimals(3)
                field.setSingleStep(0.1)
                field.setValue(value)
                field.valueChanged.connect(self.preview_mission_waypoints)
                layout.addWidget(field, row, column)
                fields.append(field)
            self.waypoint_inputs.append(fields)
        start_button = QPushButton('开始当前搬运任务')
        start_button.setObjectName('primary')
        start_button.clicked.connect(self.start_mission)
        layout.addWidget(start_button, 5, 0, 1, 4)
        pause_button = QPushButton('暂停任务')
        pause_button.clicked.connect(
            lambda: self.node.control_mission(
                ControlMission.Request.PAUSE, '暂停任务'
            )
        )
        resume_button = QPushButton('恢复任务')
        resume_button.clicked.connect(
            lambda: self.node.control_mission(
                ControlMission.Request.RESUME, '恢复任务'
            )
        )
        cancel_button = QPushButton('取消任务')
        cancel_button.setObjectName('warning')
        cancel_button.clicked.connect(
            lambda: self.node.control_mission(
                ControlMission.Request.CANCEL, '取消任务'
            )
        )
        layout.addWidget(pause_button, 6, 0)
        layout.addWidget(resume_button, 6, 1)
        layout.addWidget(cancel_button, 6, 2, 1, 2)
        return group

    def _safety_group(self):
        group = QGroupBox('安全控制')
        layout = QHBoxLayout(group)
        estop = QPushButton('触发急停')
        estop.setObjectName('danger')
        estop.clicked.connect(lambda: self.node.set_estop(True))
        release = QPushButton('释放急停')
        release.clicked.connect(lambda: self.node.set_estop(False))
        bumper = QPushButton('模拟碰撞')
        bumper.clicked.connect(lambda: self.node.set_bumper(True))
        release_bumper = QPushButton('释放碰撞条')
        release_bumper.clicked.connect(lambda: self.node.set_bumper(False))
        reset = QPushButton('安全复位')
        reset.setObjectName('warning')
        reset.clicked.connect(self.node.reset_safety)
        for button in (estop, release, bumper, release_bumper, reset):
            layout.addWidget(button)
        return group

    def _fault_group(self):
        group = QGroupBox('故障注入')
        layout = QFormLayout(group)
        self.fault_combo = QComboBox()
        self.fault_combo.setObjectName('faultSelector')
        self.fault_combo.addItems(FAULTS.keys())
        self.fault_combo.currentTextChanged.connect(self._fault_changed)
        self.fault_value = QDoubleSpinBox()
        self.fault_value.setRange(-10.0, 10.0)
        self.fault_value.setDecimals(2)
        self.fault_value.setValue(FAULTS[self.fault_combo.currentText()][1])
        self.fault_duration = QDoubleSpinBox()
        self.fault_duration.setRange(0.0, 600.0)
        self.fault_duration.setSuffix(' 秒（0 表示持续）')
        self.fault_duration.setValue(5.0)
        buttons = QWidget()
        buttons_layout = QHBoxLayout(buttons)
        buttons_layout.setContentsMargins(0, 0, 0, 0)
        apply_button = QPushButton('应用故障')
        apply_button.setObjectName('warning')
        apply_button.clicked.connect(self.apply_fault)
        clear_button = QPushButton('清除故障')
        clear_button.clicked.connect(self.node.clear_fault)
        buttons_layout.addWidget(apply_button)
        buttons_layout.addWidget(clear_button)
        layout.addRow('故障类型', self.fault_combo)
        layout.addRow('故障值', self.fault_value)
        layout.addRow('持续时间', self.fault_duration)
        layout.addRow(buttons)
        return group

    def _training_group(self):
        group = QGroupBox('凡猫测试学院实训')
        layout = QGridLayout(group)
        self.training_combo = QComboBox()
        self.training_combo.setObjectName('trainingSelector')
        self.training_combo.addItems(TRAINING_EXPERIMENTS.keys())
        start_button = QPushButton('开始实验')
        start_button.setObjectName('primary')
        start_button.clicked.connect(self.start_training)
        reset_button = QPushButton('重置实验')
        reset_button.clicked.connect(
            lambda: self.node.control_training(
                ControlTraining.Request.RESET,
                label='重置实训实验',
            )
        )
        hint = QLabel('检查点证据与评分请使用 training_control 命令行提交。')
        hint.setObjectName('subtitle')
        layout.addWidget(QLabel('实验'), 0, 0)
        layout.addWidget(self.training_combo, 0, 1, 1, 3)
        layout.addWidget(start_button, 1, 0, 1, 2)
        layout.addWidget(reset_button, 1, 2, 1, 2)
        layout.addWidget(hint, 2, 0, 1, 4)
        return group

    def _transport_fault_group(self):
        group = QGroupBox('0.4 通信与数据故障')
        layout = QGridLayout(group)
        self.transport_fault_combo = QComboBox()
        self.transport_fault_combo.setObjectName('faultSelector')
        self.transport_fault_combo.addItems(TRANSPORT_FAULTS.keys())
        self.transport_fault_combo.currentTextChanged.connect(
            self._transport_fault_changed
        )
        self.transport_fault_value = QDoubleSpinBox()
        self.transport_fault_value.setRange(0.0, 60.0)
        self.transport_fault_value.setDecimals(2)
        self.transport_fault_value.setValue(
            TRANSPORT_FAULTS[self.transport_fault_combo.currentText()][2]
        )
        self.transport_fault_duration = QDoubleSpinBox()
        self.transport_fault_duration.setRange(0.0, 600.0)
        self.transport_fault_duration.setValue(5.0)
        self.transport_fault_duration.setSuffix(' 秒（0 表示持续）')
        self.transport_fault_seed = QDoubleSpinBox()
        self.transport_fault_seed.setRange(0.0, 999999.0)
        self.transport_fault_seed.setDecimals(0)
        self.transport_fault_seed.setValue(42.0)
        apply_button = QPushButton('应用通信故障')
        apply_button.setObjectName('warning')
        apply_button.clicked.connect(self.apply_transport_fault)
        clear_button = QPushButton('清除通信故障')
        clear_button.clicked.connect(self.node.clear_transport_fault)
        snapshot_button = QPushButton('采集配置快照')
        snapshot_button.clicked.connect(self.node.capture_configuration)
        layout.addWidget(QLabel('故障类型'), 0, 0)
        layout.addWidget(self.transport_fault_combo, 0, 1, 1, 3)
        layout.addWidget(QLabel('故障值'), 1, 0)
        layout.addWidget(self.transport_fault_value, 1, 1)
        layout.addWidget(QLabel('随机种子'), 1, 2)
        layout.addWidget(self.transport_fault_seed, 1, 3)
        layout.addWidget(QLabel('持续时间'), 2, 0)
        layout.addWidget(self.transport_fault_duration, 2, 1, 1, 3)
        layout.addWidget(apply_button, 3, 0, 1, 2)
        layout.addWidget(clear_button, 3, 2)
        layout.addWidget(snapshot_button, 3, 3)
        return group

    def apply_scenario(self):
        self.node.set_scenario(SCENARIOS[self.scenario_combo.currentText()])

    def start_mission(self):
        points = self._mission_waypoint_values()
        self.node.send_mission(points[0], points[1], points[2])

    def _mission_waypoint_values(self):
        return [
            tuple(field.value() for field in fields)
            for fields in self.waypoint_inputs
        ]

    def preview_mission_waypoints(self, _value=None):
        points = self._mission_waypoint_values()
        self.node.publish_mission_waypoints(
            points[0], points[1], points[2]
        )

    def publish_initial_pose(self):
        self.node.set_initial_pose(
            *(field.value() for field in self.initial_pose_inputs)
        )

    def start_training(self):
        experiment_id = TRAINING_EXPERIMENTS[
            self.training_combo.currentText()
        ]
        self.node.control_training(
            ControlTraining.Request.START,
            experiment_id=experiment_id,
            label='开始实训实验',
        )

    def apply_fault(self):
        fault_type, _ = FAULTS[self.fault_combo.currentText()]
        self.node.apply_fault(
            fault_type, self.fault_value.value(), self.fault_duration.value()
        )

    def apply_transport_fault(self):
        target, fault_type, _ = TRANSPORT_FAULTS[
            self.transport_fault_combo.currentText()
        ]
        self.node.apply_transport_fault(
            target,
            fault_type,
            self.transport_fault_value.value(),
            self.transport_fault_duration.value(),
            round(self.transport_fault_seed.value()),
        )

    def _fault_changed(self, label):
        self.fault_value.setValue(FAULTS[label][1])

    def _transport_fault_changed(self, label):
        self.transport_fault_value.setValue(TRANSPORT_FAULTS[label][2])

    def _mission_preset_changed(self, label):
        preset = MISSION_PRESETS[MISSION_LABELS[label]]
        for fields, values in zip(
            self.waypoint_inputs,
            (preset['pickup'], preset['dropoff'], preset['charger']),
        ):
            for field, value in zip(fields, values):
                field.blockSignals(True)
                field.setValue(value)
                field.blockSignals(False)
        self.preview_mission_waypoints()

    def refresh(self):
        state = self.node.snapshot()
        self.mission_label.setText(state['mission'])
        self.mission_id_label.setText(state['mission_id'])
        self.mission_error_label.setText(state['mission_error'])
        self.localization_label.setText(state['localization'])
        self.scenario_label.setText(
            SCENARIO_LABELS.get(state['scenario'], state['scenario'])
        )
        flags = []
        if state['estop']:
            flags.append('急停已触发')
        if state['bumper']:
            flags.append('碰撞条已触发')
        self.safety_label.setText(' / '.join(flags) or state['safety'])
        self.fault_label.setText(state['fault'])
        self.obstacle_label.setText(
            '已启用' if state['dynamic_obstacle'] else '未启用'
        )
        self.training_label.setText(state['training'])
        self.hardware_label.setText(state['hardware'])
        self.transport_fault_label.setText(state['transport_fault'])
        self.recovery_label.setText(state['recovery'])
        self.system_metrics_label.setText(state['system_metrics'])
        self.battery_bar.setValue(round(state['battery'] * 100.0))
        self.progress_bar.setValue(round(state['progress'] * 100.0))
        while True:
            try:
                self.event_log.appendPlainText(self.node.events.get_nowait())
            except queue.Empty:
                break

    @staticmethod
    def _style():
        return """
            QMainWindow, QWidget#central {
                background: #111827;
                color: #e5e7eb;
                font-size: 14px;
            }
            QWidget { color: #e5e7eb; }
            QWidget#brandHeader {
                background: #0f172a;
                border: 1px solid #334155;
                border-radius: 10px;
            }
            QLabel#brandLogo {
                background: #f8fafc;
                border: 1px solid #475569;
                border-radius: 10px;
                color: #0f172a;
                font-size: 18px;
                font-weight: 700;
            }
            QLabel#title { font-size: 22px; font-weight: 700; color: #f8fafc; }
            QLabel#subtitle { color: #94a3b8; font-size: 13px; }
            QLabel#logTitle {
                color: #cbd5e1;
                font-size: 13px;
                font-weight: 700;
                padding-left: 2px;
            }
            QLabel#brandFooter {
                color: #60a5fa;
                font-size: 12px;
                font-weight: 600;
                padding: 4px 2px;
            }
            QGroupBox {
                border: 1px solid #334155;
                border-radius: 8px;
                margin-top: 10px;
                padding: 10px;
                font-weight: 600;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }
            QTabWidget::pane {
                border: 1px solid #334155;
                border-radius: 8px;
                background: #111827;
                top: -1px;
            }
            QTabBar::tab {
                background: #1e293b;
                color: #94a3b8;
                border: 1px solid #334155;
                border-bottom: none;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                min-width: 112px;
                padding: 8px 18px;
            }
            QTabBar::tab:selected {
                background: #2563eb;
                color: #ffffff;
                font-weight: 700;
            }
            QScrollArea#tabScroll {
                background: transparent;
                border: none;
            }
            QScrollArea#tabScroll > QWidget > QWidget#tabPage {
                background: #111827;
            }
            QPushButton {
                background: #334155;
                border: 0;
                border-radius: 6px;
                padding: 7px 10px;
            }
            QPushButton:hover { background: #475569; }
            QPushButton#primary { background: #2563eb; font-weight: 700; }
            QPushButton#danger { background: #dc2626; font-weight: 700; }
            QPushButton#warning { background: #d97706; font-weight: 700; }
            QComboBox, QDoubleSpinBox, QPlainTextEdit {
                background: #1e293b;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 6px;
            }
            QComboBox {
                color: #7dd3fc;
                font-weight: 700;
                padding: 6px 32px 6px 10px;
            }
            QComboBox#faultSelector { color: #fbbf24; }
            QComboBox#trainingSelector { color: #c4b5fd; }
            QComboBox:hover { border-color: #60a5fa; }
            QComboBox:focus {
                border: 2px solid #3b82f6;
                padding: 5px 31px 5px 9px;
            }
            QComboBox::drop-down {
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 26px;
                background: #273449;
                border-left: 1px solid #475569;
                border-top-right-radius: 5px;
                border-bottom-right-radius: 5px;
            }
            QComboBox::drop-down:hover { background: #334155; }
            QComboBox QAbstractItemView {
                background: #172033;
                color: #cbd5e1;
                border: 1px solid #60a5fa;
                border-radius: 4px;
                padding: 4px;
                outline: 0;
                selection-background-color: #2563eb;
                selection-color: #ffffff;
            }
            QProgressBar {
                border: 1px solid #475569;
                border-radius: 5px;
                text-align: center;
                background: #1e293b;
            }
            QProgressBar::chunk { background: #22c55e; border-radius: 4px; }
            QScrollBar:vertical {
                background: #111827;
                width: 10px;
                margin: 2px;
            }
            QScrollBar::handle:vertical {
                background: #475569;
                border-radius: 4px;
                min-height: 32px;
            }
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0;
            }
        """


def main(args=None):
    rclpy.init(args=args)
    node = OperatorNode()
    executor = MultiThreadedExecutor(num_threads=3)
    executor.add_node(node)
    spin_thread = threading.Thread(target=executor.spin, daemon=True)
    spin_thread.start()

    app = QApplication([])
    window = OperatorWindow(node)
    window.show()
    try:
        exit_code = app.exec()
    finally:
        executor.shutdown()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
    raise SystemExit(exit_code)


if __name__ == '__main__':
    main()

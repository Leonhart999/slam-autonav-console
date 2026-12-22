"""Chinese Qt panel for creating and controlling mowing missions."""

import os
import queue
import signal
import threading
import time

from ament_index_python.packages import (
    PackageNotFoundError,
    get_package_share_directory,
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon, QPixmap
from PyQt5.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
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
from rcl_interfaces.srv import SetParameters
from rclpy.action import ActionClient
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import BatteryState
from std_msgs.msg import Bool
from std_srvs.srv import SetBool, Trigger

from mower_interfaces.action import ExecuteMowingMission
from mower_interfaces.msg import (
    HardwareStatus,
    MissionStatus,
    ProximityStatus,
    SafetyStatus,
    VoiceStatus,
)
from mower_interfaces.srv import ControlMission, PlanCoverage, SetBattery

from .command_log import (
    CommandJournal,
    action_send_goal,
    parameter_set,
    service_call,
    topic_pub_once,
)
from .task_management import (
    MISSION_PRESETS,
    MowingMissionRequest,
    is_active_state,
    state_label,
)
from .scenario_orchestration import SCENARIO_PRESETS, ScenarioSequence


HARDWARE_PROFILES = {
    '通用智能割草机': {
        'id': 'generic',
        'summary': '差速底盘 / 单目相机 / 激光雷达 / 四路超声波 / 0.42 m刀盘',
    },
    'Orion X7 产品对标': {
        'id': 'orion_x7',
        'summary': (
            '741×513×259 mm / 14.3 kg / AWD / 双目+RTK / '
            '20 V 10 Ah / 0.35 m双刀盘'
        ),
    },
    'Orion X7 研究增强': {
        'id': 'orion_x7_research',
        'summary': (
            'X7双目+RTK基础 / 增配二维激光雷达和四路超声波 / '
            '适合导航与故障注入实验'
        ),
    },
}


def branding_logo_path():
    """Return the installed logo or its development-tree fallback."""
    try:
        package_root = get_package_share_directory('mower_visualization')
    except PackageNotFoundError:
        package_root = os.path.dirname(os.path.dirname(__file__))
    candidate = os.path.join(
        package_root,
        'assets',
        'branding',
        'company_logo_transparent.png',
    )
    return candidate if os.path.isfile(candidate) else ''


class MowerTaskNode(Node):
    """ROS facade whose snapshots can be safely consumed by Qt."""

    def __init__(self):
        super().__init__('mower_task_panel')
        self.lock = threading.Lock()
        self.events = queue.Queue()
        self.journal = CommandJournal()
        self.journal_path = (
            str(self.journal.path) if self.journal.path is not None else ''
        )
        self.goal_handle = None
        self.state = {
            'task_id': '—',
            'lawn_id': '—',
            'state': 'IDLE',
            'message': '等待任务',
            'coverage': 0.0,
            'battery': 0.0,
            'current_segment': 0,
            'total_segments': 0,
            'pause_count': 0,
            'return_count': 0,
            'blade_requested': False,
            'safety': '等待安全状态',
            'safety_latched': False,
            'proximity': '等待传感器',
            'active': False,
            'navigation_backend': '—',
            'navigation_state': 'IDLE',
            'replan_count': 0,
            'recovery_count': 0,
            'obstacle_stop_count': 0,
            'blocked_duration': 0.0,
            'skipped_segment_count': 0,
            'voice_enabled': False,
            'voice_state': '等待语音模块',
            'voice_backend': '—',
            'voice_event': '—',
            'voice_queue': 0,
            'voice_error': '',
            'product_profile': '等待硬件状态',
            'model_name': '—',
            'hardware_summary': '等待硬件状态',
            'cutting_width_hardware': 0.0,
        }
        latched_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.create_subscription(
            HardwareStatus,
            '/mower/hardware_status',
            self._hardware_callback,
            latched_qos,
        )
        self.create_subscription(
            MissionStatus,
            '/mower/mission_status',
            self._mission_callback,
            latched_qos,
        )
        self.create_subscription(
            SafetyStatus,
            '/mower/safety_status',
            self._safety_callback,
            10,
        )
        self.create_subscription(
            BatteryState,
            '/battery_state',
            self._battery_callback,
            10,
        )
        self.create_subscription(
            ProximityStatus,
            '/mower/proximity_status',
            self._proximity_callback,
            10,
        )
        self.create_subscription(
            VoiceStatus,
            '/mower/voice/status',
            self._voice_callback,
            latched_qos,
        )
        self.action_client = ActionClient(
            self,
            ExecuteMowingMission,
            '/mower/execute_mowing_mission',
        )
        self.control_client = self.create_client(
            ControlMission,
            '/mower/control_mission',
        )
        self.voice_enabled_client = self.create_client(
            SetBool, '/mower/voice/set_enabled'
        )
        self.voice_test_client = self.create_client(
            Trigger, '/mower/voice/test'
        )
        self.voice_stop_client = self.create_client(
            Trigger, '/mower/voice/stop'
        )
        self.voice_parameters = self.create_client(
            SetParameters, '/mower_voice/set_parameters'
        )
        self.plan_coverage_client = self.create_client(
            PlanCoverage, '/mower/plan_coverage'
        )
        self.set_battery_client = self.create_client(
            SetBattery, '/mower/set_battery'
        )
        self.injection_clients = {
            'obstacle': self.create_client(
                SetBool, '/mower/sensors/set_obstacle'
            ),
            'lidar': self.create_client(
                SetBool, '/mower/sensors/set_lidar'
            ),
            'ultrasonic': self.create_client(
                SetBool, '/mower/sensors/set_ultrasonic'
            ),
            'camera': self.create_client(
                SetBool, '/mower/sensors/set_camera'
            ),
            'rtk': self.create_client(
                SetBool, '/mower/sensors/set_rtk'
            ),
            'reset_safety': self.create_client(
                Trigger, '/mower/reset_safety'
            ),
            'reset_simulation': self.create_client(
                Trigger, '/mower/reset_simulation'
            ),
        }
        self.injection_service_names = {
            'obstacle': '/mower/sensors/set_obstacle',
            'lidar': '/mower/sensors/set_lidar',
            'ultrasonic': '/mower/sensors/set_ultrasonic',
            'camera': '/mower/sensors/set_camera',
            'rtk': '/mower/sensors/set_rtk',
            'reset_safety': '/mower/reset_safety',
            'reset_simulation': '/mower/reset_simulation',
        }
        self.safety_publishers = {
            'emergency_stop': self.create_publisher(
                Bool, '/emergency_stop', 10
            ),
            'bumper': self.create_publisher(Bool, '/bumper', 10),
            'lifted': self.create_publisher(Bool, '/mower/lifted', 10),
            'tilted': self.create_publisher(Bool, '/mower/tilted', 10),
        }
        target = self.journal_path or '内存（文件创建失败）'
        self.log(f'日志监控已启动；会话文件：{target}')

    def snapshot(self):
        with self.lock:
            return dict(self.state)

    def _set_values(self, **values):
        with self.lock:
            self.state.update(values)

    def log(self, message, level='info'):
        self.events.put(self.journal.append(level, str(message)))

    def log_command(self, label, command):
        prefix = '$ ' if command.startswith('ros2 ') else ''
        self.log(f'{label}\n{prefix}{command}', level='command')

    def _mission_callback(self, message):
        self._set_values(
            task_id=message.task_id or '—',
            lawn_id=message.lawn_id or '—',
            state=message.state,
            message=message.message,
            coverage=float(message.coverage_ratio),
            battery=float(message.battery_percentage),
            current_segment=int(message.current_segment),
            total_segments=int(message.total_segments),
            pause_count=int(message.pause_count),
            return_count=int(message.return_count),
            blade_requested=bool(message.blade_requested),
            navigation_backend=message.navigation_backend or '—',
            navigation_state=message.navigation_state or 'IDLE',
            replan_count=int(message.replan_count),
            recovery_count=int(message.recovery_count),
            obstacle_stop_count=int(message.obstacle_stop_count),
            blocked_duration=float(message.blocked_duration),
            skipped_segment_count=int(message.skipped_segment_count),
            active=is_active_state(message.state),
        )

    def _hardware_callback(self, message):
        sensors = [
            '双目' if message.stereo_camera else '单目',
            'RTK' if message.rtk_enabled else '无RTK',
            '激光' if message.lidar_enabled else '无激光',
            '超声' if message.ultrasonic_enabled else '无超声',
        ]
        approximation = ' / 运动学近似' if message.kinematic_approximation else ''
        self._set_values(
            product_profile=message.product_profile,
            model_name=message.model_name,
            cutting_width_hardware=float(message.cutting_width),
            hardware_summary=(
                f'{message.drive_type} / {message.rtk_fix} / '
                f'{message.battery_voltage:.0f}V '
                f'{message.battery_capacity_ah:.0f}Ah / '
                f'{message.waterproof_rating} / {" · ".join(sensors)}'
                f'{approximation}'
            ),
        )

    def _safety_callback(self, message):
        reason = message.stop_reason or '正常'
        if message.command_timed_out and not self.snapshot()['active']:
            reason = '待机（无运动指令）'
        self._set_values(
            safety=reason,
            safety_latched=bool(message.latched),
        )

    def _battery_callback(self, message):
        self._set_values(battery=float(message.percentage))

    def _proximity_callback(self, message):
        self._set_values(
            proximity=(
                f'{message.state} / {message.source or "无"} / '
                f'前向 {message.front_distance:.2f} m'
            )
        )

    def _voice_callback(self, message):
        self._set_values(
            voice_enabled=bool(message.enabled),
            voice_state=message.state,
            voice_backend=message.backend or '—',
            voice_event=message.current_event_id or '—',
            voice_queue=int(message.queue_size),
            voice_error=message.last_error,
        )

    def set_voice_enabled(self, enabled):
        self.log_command(
            '开启语音' if enabled else '静音',
            service_call(
                '/mower/voice/set_enabled',
                'std_srvs/srv/SetBool',
                {'data': bool(enabled)},
            ),
        )
        if not self.voice_enabled_client.wait_for_service(timeout_sec=0.5):
            self.log('语音设置失败：语音服务尚未就绪')
            return
        request = SetBool.Request(data=bool(enabled))
        future = self.voice_enabled_client.call_async(request)
        future.add_done_callback(
            lambda completed: self._voice_service_result(
                completed, '开启语音' if enabled else '静音'
            )
        )

    def test_voice(self):
        self._call_voice_trigger(
            self.voice_test_client, '测试播报', '/mower/voice/test'
        )

    def stop_voice(self):
        self._call_voice_trigger(
            self.voice_stop_client, '停止播报', '/mower/voice/stop'
        )

    def _call_voice_trigger(self, client, label, service_name):
        self.log_command(
            label,
            service_call(service_name, 'std_srvs/srv/Trigger', {}),
        )
        if not client.wait_for_service(timeout_sec=0.5):
            self.log(f'{label}失败：语音服务尚未就绪')
            return
        future = client.call_async(Trigger.Request())
        future.add_done_callback(
            lambda completed: self._voice_service_result(completed, label)
        )

    def _voice_service_result(self, future, label):
        try:
            response = future.result()
            outcome = '成功' if response.success else '失败'
            self.log(f'{label}{outcome}：{response.message}')
        except Exception as error:  # pragma: no cover - transport failure
            self.log(f'{label}调用异常：{error}')

    def set_voice_volume(self, volume):
        self.log_command(
            '设置语音音量',
            parameter_set('/mower_voice', 'volume', float(volume)),
        )
        if not self.voice_parameters.wait_for_service(timeout_sec=0.5):
            self.log('设置音量失败：参数服务尚未就绪')
            return
        parameter = Parameter(
            'volume', Parameter.Type.DOUBLE, float(volume)
        )
        request = SetParameters.Request()
        request.parameters = [parameter.to_parameter_msg()]
        future = self.voice_parameters.call_async(request)
        future.add_done_callback(self._voice_volume_result)

    def _voice_volume_result(self, future):
        try:
            results = future.result().results
            if results and all(result.successful for result in results):
                self.log('语音音量设置成功')
                return
            reason = next(
                (result.reason for result in results if not result.successful),
                '未知错误',
            )
            self.log(f'语音音量设置失败：{reason}')
        except Exception as error:  # pragma: no cover - transport failure
            self.log(f'设置音量异常：{error}')

    def request_coverage_plan(self, values):
        """Request the same coverage plan exposed by the command manual."""
        request = PlanCoverage.Request()
        request.min_x = float(values['min_x'])
        request.min_y = float(values['min_y'])
        request.max_x = float(values['max_x'])
        request.max_y = float(values['max_y'])
        request.cutting_width = float(values['cutting_width'])
        request.overlap_ratio = float(values['overlap_ratio'])
        request.safety_margin = float(values['safety_margin'])
        request.sweep_angle = float(values['sweep_angle'])
        payload = {
            'min_x': request.min_x,
            'min_y': request.min_y,
            'max_x': request.max_x,
            'max_y': request.max_y,
            'cutting_width': request.cutting_width,
            'overlap_ratio': request.overlap_ratio,
            'safety_margin': request.safety_margin,
            'sweep_angle': request.sweep_angle,
        }
        self.log_command(
            '请求覆盖路径规划',
            service_call(
                '/mower/plan_coverage',
                'mower_interfaces/srv/PlanCoverage',
                payload,
            ),
        )
        if request.min_x >= request.max_x or request.min_y >= request.max_y:
            self.log('规划注入失败：工作区最小坐标必须小于最大坐标')
            return
        if not self.plan_coverage_client.wait_for_service(timeout_sec=0.5):
            self.log('规划注入失败：覆盖规划服务尚未就绪')
            return
        future = self.plan_coverage_client.call_async(request)
        future.add_done_callback(self._coverage_plan_result)
        self.log('已提交覆盖路径规划请求')

    def _coverage_plan_result(self, future):
        try:
            response = future.result()
            if response.success:
                self.log(
                    f'覆盖规划成功：{response.lane_count} 条航带，'
                    f'预计 {response.estimated_distance:.2f} m'
                )
            else:
                self.log(f'覆盖规划失败：{response.message}')
        except Exception as error:  # pragma: no cover - transport failure
            self.log(f'覆盖规划调用异常：{error}')

    def inject_battery(self, percentage):
        request = SetBattery.Request()
        request.percentage = float(percentage) / 100.0
        self.log_command(
            f'注入电量 {percentage:.0f}%',
            service_call(
                '/mower/set_battery',
                'mower_interfaces/srv/SetBattery',
                {'percentage': request.percentage},
            ),
        )
        self._call_injection_service(
            self.set_battery_client,
            request,
            f'注入电量 {percentage:.0f}%',
        )

    def inject_switch(self, target, enabled):
        labels = {
            'obstacle': ('障碍物出现', '障碍物清除'),
            'lidar': ('激光雷达恢复', '激光雷达关闭'),
            'ultrasonic': ('超声波恢复', '超声波关闭'),
            'camera': ('相机恢复', '相机关闭'),
            'rtk': ('RTK恢复固定解', 'RTK信号中断'),
        }
        label = labels[target][0 if enabled else 1]
        self.log_command(
            label,
            service_call(
                self.injection_service_names[target],
                'std_srvs/srv/SetBool',
                {'data': bool(enabled)},
            ),
        )
        self._call_injection_service(
            self.injection_clients[target],
            SetBool.Request(data=bool(enabled)),
            label,
        )

    def reset_injection(self, target):
        labels = {
            'reset_safety': '复位安全锁存',
            'reset_simulation': '复位二维仿真',
        }
        self.log_command(
            labels[target],
            service_call(
                self.injection_service_names[target],
                'std_srvs/srv/Trigger',
                {},
            ),
        )
        self._call_injection_service(
            self.injection_clients[target],
            Trigger.Request(),
            labels[target],
        )

    def publish_safety_input(self, target, active):
        labels = {
            'emergency_stop': '急停',
            'bumper': '碰撞',
            'lifted': '抬起',
            'tilted': '倾倒',
        }
        topics = {
            'emergency_stop': '/emergency_stop',
            'bumper': '/bumper',
            'lifted': '/mower/lifted',
            'tilted': '/mower/tilted',
        }
        action = '触发' if active else '解除'
        self.log_command(
            f'{action}{labels[target]}',
            topic_pub_once(
                topics[target],
                'std_msgs/msg/Bool',
                {'data': bool(active)},
            ),
        )
        self.safety_publishers[target].publish(Bool(data=bool(active)))
        self.log(f'已发布{action}{labels[target]}输入')

    def _call_injection_service(self, client, request, label):
        if not client.wait_for_service(timeout_sec=0.5):
            self.log(f'{label}失败：服务尚未就绪')
            return
        try:
            future = client.call_async(request)
            future.add_done_callback(
                lambda completed: self._injection_service_result(
                    completed, label
                )
            )
        except Exception as error:  # pragma: no cover - transport failure
            self.log(f'{label}调用异常：{error}')

    def _injection_service_result(self, future, label):
        try:
            response = future.result()
            success = bool(getattr(response, 'success', True))
            message = getattr(response, 'message', '')
            outcome = '成功' if success else '失败'
            suffix = f'：{message}' if message else ''
            self.log(f'{label}{outcome}{suffix}')
        except Exception as error:  # pragma: no cover - transport failure
            self.log(f'{label}调用异常：{error}')

    def send_mission(self, request):
        try:
            request.validate()
        except ValueError as error:
            self.log(f'任务参数无效：{error}')
            return
        if self.snapshot()['active']:
            self.log('当前已有任务在执行')
            return
        if not self.action_client.wait_for_server(timeout_sec=0.5):
            self.log('任务服务器尚未就绪')
            return
        goal = ExecuteMowingMission.Goal()
        goal.lawn_id = request.lawn_id.strip()
        goal.target_coverage_ratio = request.target_coverage_ratio
        goal.cutting_width = request.cutting_width
        goal.overlap_ratio = request.overlap_ratio
        goal.sweep_angle = request.sweep_angle
        goal.include_edge_pass = request.include_edge_pass
        goal.enable_recharge = request.enable_recharge
        self.log_command(
            '下发割草任务',
            action_send_goal(
                '/mower/execute_mowing_mission',
                'mower_interfaces/action/ExecuteMowingMission',
                {
                    'lawn_id': goal.lawn_id,
                    'target_coverage_ratio': goal.target_coverage_ratio,
                    'cutting_width': goal.cutting_width,
                    'overlap_ratio': goal.overlap_ratio,
                    'sweep_angle': goal.sweep_angle,
                    'include_edge_pass': goal.include_edge_pass,
                    'enable_recharge': goal.enable_recharge,
                },
                feedback=True,
            ),
        )
        self._set_values(active=True, state='PLANNING', message='正在下发任务')
        self.log(f'正在下发割草任务：{goal.lawn_id}')
        future = self.action_client.send_goal_async(
            goal,
            feedback_callback=self._feedback_callback,
        )
        future.add_done_callback(self._goal_response)

    def _goal_response(self, future):
        try:
            handle = future.result()
            if not handle.accepted:
                self._set_values(active=False, state='IDLE')
                self.log('任务被拒绝，请检查电量、安全状态或现有任务')
                return
            self.goal_handle = handle
            self.log('任务已接受')
            handle.get_result_async().add_done_callback(self._mission_result)
        except Exception as error:  # pragma: no cover - transport failure
            self._set_values(active=False, state='IDLE')
            self.log(f'任务下发失败：{error}')

    def _feedback_callback(self, feedback_message):
        feedback = feedback_message.feedback
        self._set_values(
            state=feedback.state,
            coverage=float(feedback.coverage_ratio),
            battery=float(feedback.battery_percentage),
            current_segment=int(feedback.current_segment),
            total_segments=int(feedback.total_segments),
            pause_count=int(feedback.pause_count),
            return_count=int(feedback.return_count),
            active=True,
        )

    def _mission_result(self, future):
        try:
            result = future.result().result
            self._set_values(
                state=result.final_state,
                message=result.message,
                coverage=float(result.final_coverage_ratio),
                active=False,
            )
            self.log(
                f'任务结束：{state_label(result.final_state)}；'
                f'{result.message}'
            )
            if result.json_report_path:
                self.log(f'任务报告：{result.json_report_path}')
        except Exception as error:  # pragma: no cover - transport failure
            self._set_values(active=False)
            self.log(f'读取任务结果失败：{error}')
        finally:
            self.goal_handle = None

    def control_mission(self, command):
        labels = {
            'pause': '暂停任务',
            'resume': '恢复任务',
            'replan': '重新规划',
            'skip': '跳过当前段',
        }
        label = labels[command]
        self.log_command(
            label,
            service_call(
                '/mower/control_mission',
                'mower_interfaces/srv/ControlMission',
                {'command': command},
            ),
        )
        if not self.snapshot()['active']:
            self.log(f'{label}失败：当前没有活动任务')
            return
        if not self.control_client.wait_for_service(timeout_sec=0.5):
            self.log(f'{label}失败：控制服务尚未就绪')
            return
        request = ControlMission.Request(command=command)
        future = self.control_client.call_async(request)
        future.add_done_callback(
            lambda completed: self._control_result(completed, label)
        )

    def _control_result(self, future, label):
        try:
            response = future.result()
            outcome = '成功' if response.success else '失败'
            self.log(f'{label}{outcome}：{response.message}')
        except Exception as error:  # pragma: no cover - transport failure
            self.log(f'{label}调用异常：{error}')

    def cancel_mission(self):
        self.log_command(
            '取消当前任务',
            '[ROS API] ActionClient.cancel_goal_async('
            '/mower/execute_mowing_mission)',
        )
        if self.goal_handle is None:
            self.log('取消任务失败：当前没有可取消的 Action 目标')
            return
        self.log('正在请求取消任务……')
        future = self.goal_handle.cancel_goal_async()
        future.add_done_callback(self._cancel_result)

    def _cancel_result(self, future):
        try:
            response = future.result()
            if response.goals_canceling:
                self.log('取消请求已接受')
            else:
                self.log('取消请求未被接受')
        except Exception as error:  # pragma: no cover - transport failure
            self.log(f'取消任务异常：{error}')


class MowerTaskWindow(QMainWindow):
    """Compact task console modeled after the warehouse operator panel."""

    def __init__(self, node):
        super().__init__()
        self.node = node
        self.logo_path = branding_logo_path()
        self.setWindowTitle('凡猫测试学院｜智能割草机任务管理')
        if self.logo_path:
            self.setWindowIcon(QIcon(self.logo_path))
        self.resize(640, 940)
        self.setStyleSheet(self._style())
        self.applied_hardware_profile = ''
        self.detected_hardware_profile = ''
        self.scenario_sequence = ScenarioSequence()
        self.scenario_last_label = ''

        central = QWidget()
        central.setObjectName('central')
        layout = QVBoxLayout(central)
        layout.setSpacing(12)
        layout.addWidget(self._header())

        self.tabs = QTabWidget()
        task_page = QWidget()
        task_layout = QVBoxLayout(task_page)
        task_layout.setContentsMargins(4, 8, 4, 4)
        task_layout.addWidget(self._status_group())
        task_layout.addWidget(self._task_group())
        task_layout.addWidget(self._voice_group())
        task_layout.addWidget(self._control_group())
        self.tabs.addTab(self._scrollable_page(task_page), '任务管理')
        self.tabs.addTab(self._injection_page(), '测试注入')
        hardware_page = QWidget()
        hardware_layout = QVBoxLayout(hardware_page)
        hardware_layout.setContentsMargins(4, 8, 4, 4)
        hardware_layout.addWidget(self._hardware_configuration_group())
        hardware_layout.addStretch(1)
        self.tabs.addTab(
            self._scrollable_page(hardware_page), '硬件配置'
        )
        layout.addWidget(self.tabs)

        layout.addWidget(self._log_monitor_group(), stretch=1)
        footer = QLabel('凡猫测试学院｜机器人软件测试与自动化实训')
        footer.setObjectName('footer')
        layout.addWidget(footer)
        self.setCentralWidget(central)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(200)

    def _header(self):
        widget = QWidget()
        widget.setObjectName('brandHeader')
        layout = QHBoxLayout(widget)
        logo = QLabel()
        logo.setObjectName('brandLogo')
        logo.setFixedSize(76, 76)
        logo.setAlignment(Qt.AlignCenter)
        if self.logo_path:
            pixmap = QPixmap(self.logo_path)
            logo.setPixmap(
                pixmap.scaled(
                    72,
                    72,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation,
                )
            )
        text = QWidget()
        text_layout = QVBoxLayout(text)
        text_layout.setContentsMargins(0, 4, 0, 4)
        title = QLabel('智能割草机 · 任务管理')
        title.setObjectName('title')
        subtitle = QLabel('任务管理、状态观测与可控测试注入')
        subtitle.setObjectName('subtitle')
        text_layout.addWidget(title)
        text_layout.addWidget(subtitle)
        layout.addWidget(logo)
        layout.addWidget(text, stretch=1)
        return widget

    def _log_monitor_group(self):
        group = QGroupBox('日志监控')
        layout = QVBoxLayout(group)
        toolbar = QHBoxLayout()
        journal_path = getattr(self.node, 'journal_path', '')
        if not isinstance(journal_path, str) or not journal_path:
            journal_path = '未启用文件记录'
        self.log_path_value = QLabel(f'会话文件：{journal_path}')
        self.log_path_value.setObjectName('logPath')
        self.log_path_value.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.log_path_value.setWordWrap(True)
        self.auto_scroll_log = QCheckBox('自动滚动')
        self.auto_scroll_log.setChecked(True)
        copy_button = QPushButton('复制全部')
        copy_button.clicked.connect(self.copy_log_to_clipboard)
        clear_button = QPushButton('清空视图')
        clear_button.clicked.connect(self.clear_log_view)
        toolbar.addWidget(self.log_path_value, stretch=1)
        toolbar.addWidget(self.auto_scroll_log)
        toolbar.addWidget(copy_button)
        toolbar.addWidget(clear_button)
        layout.addLayout(toolbar)

        self.event_log = QPlainTextEdit()
        self.event_log.setObjectName('logMonitor')
        self.event_log.setReadOnly(True)
        self.event_log.setMaximumBlockCount(1000)
        self.event_log.setPlaceholderText(
            'ROS 2 执行指令和异步调用结果将在这里显示'
        )
        layout.addWidget(self.event_log)
        return group

    @staticmethod
    def _scrollable_page(content):
        scroll = QScrollArea()
        scroll.setObjectName('tabScroll')
        scroll.setWidgetResizable(True)
        scroll.setWidget(content)
        return scroll

    def copy_log_to_clipboard(self):
        QApplication.clipboard().setText(self.event_log.toPlainText())

    def clear_log_view(self):
        self.event_log.clear()

    def _status_group(self):
        group = QGroupBox('实时状态')
        layout = QGridLayout(group)
        self.state_value = QLabel('待机')
        self.task_id_value = QLabel('—')
        self.lawn_id_value = QLabel('—')
        self.segment_value = QLabel('0 / 0')
        self.operation_count_value = QLabel('暂停 0 / 返充 0')
        self.navigation_value = QLabel('等待导航状态')
        self.navigation_value.setWordWrap(True)
        self.safety_value = QLabel('等待安全状态')
        self.proximity_value = QLabel('等待传感器')
        self.blade_value = QLabel('已关闭')
        self.message_value = QLabel('等待任务')
        self.message_value.setWordWrap(True)
        self.model_value = QLabel('等待硬件状态')
        self.model_value.setWordWrap(True)
        self.hardware_value = QLabel('等待硬件状态')
        self.hardware_value.setWordWrap(True)
        self.coverage_bar = QProgressBar()
        self.coverage_bar.setRange(0, 100)
        self.battery_bar = QProgressBar()
        self.battery_bar.setRange(0, 100)
        rows = (
            ('任务状态', self.state_value),
            ('产品型号', self.model_value),
            ('硬件状态', self.hardware_value),
            ('任务 ID', self.task_id_value),
            ('草坪 ID', self.lawn_id_value),
            ('路径段', self.segment_value),
            ('任务计数', self.operation_count_value),
            ('导航状态', self.navigation_value),
            ('安全状态', self.safety_value),
            ('近障感知', self.proximity_value),
            ('刀盘请求', self.blade_value),
            ('状态说明', self.message_value),
            ('覆盖率', self.coverage_bar),
            ('电量', self.battery_bar),
        )
        for row, (label, widget) in enumerate(rows):
            layout.addWidget(QLabel(label), row, 0)
            layout.addWidget(widget, row, 1)
        return group

    def _hardware_configuration_group(self):
        group = QGroupBox('硬件配置')
        layout = QGridLayout(group)
        self.hardware_profile_selector = QComboBox()
        self.hardware_profile_selector.addItems(HARDWARE_PROFILES.keys())
        self.hardware_profile_selector.currentTextChanged.connect(
            self.update_hardware_profile_preview
        )
        self.hardware_profile_summary = QLabel()
        self.hardware_profile_summary.setWordWrap(True)
        self.hardware_launch_command = QLineEdit()
        self.hardware_launch_command.setReadOnly(True)
        copy_button = QPushButton('复制重启命令')
        copy_button.clicked.connect(self.copy_hardware_launch_command)
        note = QLabel(
            '硬件配置会改变URDF和传感器拓扑，需要停止当前仿真后使用上述命令重启。'
        )
        note.setObjectName('hardwareNote')
        note.setWordWrap(True)
        layout.addWidget(QLabel('配置预设'), 0, 0)
        layout.addWidget(self.hardware_profile_selector, 0, 1, 1, 2)
        layout.addWidget(QLabel('配置摘要'), 1, 0)
        layout.addWidget(self.hardware_profile_summary, 1, 1, 1, 2)
        layout.addWidget(QLabel('启动命令'), 2, 0)
        layout.addWidget(self.hardware_launch_command, 2, 1)
        layout.addWidget(copy_button, 2, 2)
        layout.addWidget(note, 3, 0, 1, 3)
        self.update_hardware_profile_preview(
            self.hardware_profile_selector.currentText()
        )
        return group

    def update_hardware_profile_preview(self, label):
        profile = HARDWARE_PROFILES[label]
        self.hardware_profile_summary.setText(profile['summary'])
        self.hardware_launch_command.setText(
            'ros2 launch mower_bringup mower_sil.launch.py '
            f"mower_model:={profile['id']}"
        )
        self.hardware_launch_command.setCursorPosition(0)

    def copy_hardware_launch_command(self):
        command = self.hardware_launch_command.text()
        QApplication.clipboard().setText(command)
        self.node.log_command('复制硬件配置重启命令', command)

    def select_detected_hardware_profile(self, profile_id):
        for index, profile in enumerate(HARDWARE_PROFILES.values()):
            if profile['id'] == profile_id:
                self.hardware_profile_selector.setCurrentIndex(index)
                self.detected_hardware_profile = profile_id
                return

    def _task_group(self):
        group = QGroupBox('割草任务')
        layout = QFormLayout(group)
        self.preset = QComboBox()
        self.preset.addItems(MISSION_PRESETS.keys())
        self.preset.currentTextChanged.connect(self.apply_preset)
        self.lawn_id = QLineEdit()
        self.target_coverage = self._spin(1.0, 100.0, 98.0, '%', 1.0)
        self.cutting_width = self._spin(0.10, 2.00, 0.42, ' m', 0.01)
        self.overlap = self._spin(0.0, 95.0, 10.0, '%', 1.0)
        self.edge_pass = QCheckBox('包含边缘收尾路径')
        self.recharge = QCheckBox('允许低电返充后断点续作')
        layout.addRow('任务预设', self.preset)
        layout.addRow('草坪 ID', self.lawn_id)
        layout.addRow('目标覆盖率', self.target_coverage)
        layout.addRow('刀盘宽度', self.cutting_width)
        layout.addRow('路径重叠率', self.overlap)
        layout.addRow('', self.edge_pass)
        layout.addRow('', self.recharge)
        self.apply_preset(self.preset.currentText())
        return group

    @staticmethod
    def _spin(minimum, maximum, value, suffix, step):
        field = QDoubleSpinBox()
        field.setRange(minimum, maximum)
        field.setDecimals(2)
        field.setSingleStep(step)
        field.setSuffix(suffix)
        field.setValue(value)
        return field

    def _control_group(self):
        group = QGroupBox('任务控制')
        layout = QVBoxLayout(group)
        self.start_button = QPushButton('开始当前割草任务')
        self.start_button.setObjectName('primary')
        self.start_button.clicked.connect(self.start_mission)
        layout.addWidget(self.start_button)
        row = QHBoxLayout()
        self.pause_button = QPushButton('暂停任务')
        self.pause_button.clicked.connect(
            lambda: self.node.control_mission('pause')
        )
        self.resume_button = QPushButton('恢复任务')
        self.resume_button.clicked.connect(
            lambda: self.node.control_mission('resume')
        )
        self.cancel_button = QPushButton('取消任务')
        self.cancel_button.setObjectName('warning')
        self.cancel_button.clicked.connect(self.node.cancel_mission)
        self.replan_button = QPushButton('重新规划')
        self.replan_button.clicked.connect(
            lambda: self.node.control_mission('replan')
        )
        self.skip_button = QPushButton('跳过当前段')
        self.skip_button.clicked.connect(
            lambda: self.node.control_mission('skip')
        )
        for button in (
            self.pause_button,
            self.resume_button,
            self.cancel_button,
        ):
            row.addWidget(button)
        layout.addLayout(row)
        navigation_row = QHBoxLayout()
        navigation_row.addWidget(self.replan_button)
        navigation_row.addWidget(self.skip_button)
        layout.addLayout(navigation_row)
        return group

    def _voice_group(self):
        group = QGroupBox('语音播报')
        layout = QGridLayout(group)
        self.voice_status_value = QLabel('等待语音模块')
        self.voice_status_value.setWordWrap(True)
        self.voice_volume = self._spin(0.0, 1.0, 0.80, '', 0.05)
        self.voice_volume.setDecimals(2)
        self.voice_volume_apply = QPushButton('应用音量')
        self.voice_volume_apply.clicked.connect(
            lambda: self.node.set_voice_volume(self.voice_volume.value())
        )
        self.voice_enable_button = QPushButton('开启语音')
        self.voice_enable_button.clicked.connect(
            lambda: self.node.set_voice_enabled(True)
        )
        self.voice_mute_button = QPushButton('静音')
        self.voice_mute_button.clicked.connect(
            lambda: self.node.set_voice_enabled(False)
        )
        self.voice_test_button = QPushButton('测试播报')
        self.voice_test_button.clicked.connect(self.node.test_voice)
        self.voice_stop_button = QPushButton('停止当前播报')
        self.voice_stop_button.clicked.connect(self.node.stop_voice)

        layout.addWidget(QLabel('状态'), 0, 0)
        layout.addWidget(self.voice_status_value, 0, 1, 1, 3)
        layout.addWidget(QLabel('音量'), 1, 0)
        layout.addWidget(self.voice_volume, 1, 1)
        layout.addWidget(self.voice_volume_apply, 1, 2, 1, 2)
        for column, button in enumerate((
            self.voice_enable_button,
            self.voice_mute_button,
            self.voice_test_button,
            self.voice_stop_button,
        )):
            layout.addWidget(button, 2, column)
        return group

    def _injection_page(self):
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(4, 8, 4, 4)
        layout.addWidget(self._scenario_group())
        layout.addWidget(self._coverage_injection_group())
        layout.addWidget(self._battery_injection_group())
        layout.addWidget(self._sensor_injection_group())
        layout.addWidget(self._safety_injection_group())
        layout.addWidget(self._reset_injection_group())
        layout.addStretch(1)
        return self._scrollable_page(content)

    def _scenario_group(self):
        group = QGroupBox('自动测试场景')
        layout = QGridLayout(group)
        self.scenario_selector = QComboBox()
        for preset in SCENARIO_PRESETS.values():
            self.scenario_selector.addItem(preset.label, preset.scenario_id)
        self.scenario_selector.currentIndexChanged.connect(
            self.update_scenario_preview
        )
        self.scenario_description = QLabel()
        self.scenario_description.setWordWrap(True)
        self.scenario_duration = self._spin(
            ScenarioSequence.MIN_DURATION,
            ScenarioSequence.MAX_DURATION,
            8.0,
            ' s',
            1.0,
        )
        self.scenario_duration.setDecimals(0)
        self.scenario_status = QLabel('待机')
        self.scenario_status.setObjectName('scenarioStatus')
        self.scenario_start_button = QPushButton('运行场景')
        self.scenario_start_button.setObjectName('primary')
        self.scenario_start_button.clicked.connect(self.start_scenario)
        self.scenario_cancel_button = QPushButton('取消并恢复')
        self.scenario_cancel_button.setObjectName('warning')
        self.scenario_cancel_button.setEnabled(False)
        self.scenario_cancel_button.clicked.connect(self.cancel_scenario)
        layout.addWidget(QLabel('场景预设'), 0, 0)
        layout.addWidget(self.scenario_selector, 0, 1, 1, 3)
        layout.addWidget(QLabel('场景说明'), 1, 0)
        layout.addWidget(self.scenario_description, 1, 1, 1, 3)
        layout.addWidget(QLabel('故障持续'), 2, 0)
        layout.addWidget(self.scenario_duration, 2, 1)
        layout.addWidget(QLabel('运行状态'), 2, 2)
        layout.addWidget(self.scenario_status, 2, 3)
        layout.addWidget(self.scenario_start_button, 3, 0, 1, 2)
        layout.addWidget(self.scenario_cancel_button, 3, 2, 1, 2)
        self.update_scenario_preview()
        return group

    def update_scenario_preview(self, _index=None):
        scenario_id = self.scenario_selector.currentData()
        preset = SCENARIO_PRESETS[scenario_id]
        self.scenario_description.setText(preset.description)
        self.scenario_duration.setValue(preset.default_duration)

    def start_scenario(self):
        scenario_id = self.scenario_selector.currentData()
        preset = SCENARIO_PRESETS[scenario_id]
        try:
            actions = self.scenario_sequence.start(
                scenario_id,
                self.scenario_duration.value(),
                time.monotonic(),
            )
        except (RuntimeError, ValueError) as error:
            self.node.log(f'场景启动失败：{error}', level='scenario')
            return
        self.scenario_last_label = preset.label
        self.node.log(
            f'场景开始：{preset.label}；'
            f'故障窗口 {self.scenario_duration.value():.0f} 秒',
            level='scenario',
        )
        self._dispatch_scenario_actions(actions)
        self._set_scenario_controls(True)
        self._refresh_scenario_status(time.monotonic())

    def cancel_scenario(self):
        actions = self.scenario_sequence.cancel()
        if not actions:
            return
        self._dispatch_scenario_actions(actions)
        self.node.log(
            f'场景取消并恢复：{self.scenario_last_label}',
            level='scenario',
        )
        self.scenario_status.setText('已取消，恢复指令已发送')
        self._set_scenario_controls(False)

    def _dispatch_scenario_actions(self, actions):
        for action in actions:
            self.node.inject_switch(action.target, action.enabled)

    def _set_scenario_controls(self, running):
        self.scenario_selector.setEnabled(not running)
        self.scenario_duration.setEnabled(not running)
        self.scenario_start_button.setEnabled(not running)
        self.scenario_cancel_button.setEnabled(running)
        for button in self.sensor_injection_buttons:
            button.setEnabled(not running)

    def _refresh_scenario_status(self, now):
        if not self.scenario_sequence.active:
            return
        remaining = self.scenario_sequence.remaining(now)
        self.scenario_status.setText(
            f'运行中：{self.scenario_last_label} / 剩余 {remaining:.1f} s'
        )
        recovery = self.scenario_sequence.tick(now)
        if not recovery:
            return
        self._dispatch_scenario_actions(recovery)
        self.node.log(
            f'场景完成并自动恢复：{self.scenario_last_label}',
            level='scenario',
        )
        self.scenario_status.setText('已完成，恢复指令已发送')
        self._set_scenario_controls(False)

    def _coverage_injection_group(self):
        group = QGroupBox('覆盖路径规划注入')
        layout = QGridLayout(group)
        self.plan_min_x = self._spin(-100.0, 100.0, -4.0, ' m', 0.1)
        self.plan_min_y = self._spin(-100.0, 100.0, -3.0, ' m', 0.1)
        self.plan_max_x = self._spin(-100.0, 100.0, 4.0, ' m', 0.1)
        self.plan_max_y = self._spin(-100.0, 100.0, 3.0, ' m', 0.1)
        self.plan_cutting_width = self._spin(
            0.10, 2.00, 0.42, ' m', 0.01
        )
        self.plan_overlap = self._spin(0.0, 95.0, 10.0, '%', 1.0)
        self.plan_safety_margin = self._spin(
            0.0, 10.0, 0.25, ' m', 0.05
        )
        self.plan_sweep_angle = self._spin(
            -3.14, 3.14, 0.0, ' rad', 0.05
        )
        fields = (
            ('最小 X', self.plan_min_x, '最小 Y', self.plan_min_y),
            ('最大 X', self.plan_max_x, '最大 Y', self.plan_max_y),
            (
                '刀盘宽度',
                self.plan_cutting_width,
                '重叠率',
                self.plan_overlap,
            ),
            (
                '安全边距',
                self.plan_safety_margin,
                '扫描角',
                self.plan_sweep_angle,
            ),
        )
        for row, (left_label, left, right_label, right) in enumerate(fields):
            layout.addWidget(QLabel(left_label), row, 0)
            layout.addWidget(left, row, 1)
            layout.addWidget(QLabel(right_label), row, 2)
            layout.addWidget(right, row, 3)
        button = QPushButton('请求覆盖路径规划')
        button.setObjectName('primary')
        button.clicked.connect(self.request_coverage_plan)
        layout.addWidget(button, len(fields), 0, 1, 4)
        return group

    def _battery_injection_group(self):
        group = QGroupBox('模拟电量')
        layout = QGridLayout(group)
        self.injected_battery = self._spin(0.0, 100.0, 100.0, '%', 1.0)
        apply_button = QPushButton('应用当前电量')
        apply_button.clicked.connect(
            lambda: self.node.inject_battery(self.injected_battery.value())
        )
        layout.addWidget(QLabel('目标电量'), 0, 0)
        layout.addWidget(self.injected_battery, 0, 1)
        layout.addWidget(apply_button, 0, 2, 1, 2)
        presets = (
            ('低电返充 19%', 19.0),
            ('严重低电 4%', 4.0),
            ('恢复满电 100%', 100.0),
        )
        for column, (label, value) in enumerate(presets):
            button = QPushButton(label)
            button.clicked.connect(
                lambda _checked=False, percentage=value: (
                    self.apply_battery_preset(percentage)
                )
            )
            layout.addWidget(button, 1, column + 1)
        return group

    def _sensor_injection_group(self):
        group = QGroupBox('障碍物与传感器')
        layout = QGridLayout(group)
        self.sensor_injection_buttons = []
        rows = (
            ('确定性障碍物', '障碍物出现', '障碍物清除', 'obstacle'),
            ('激光雷达', '恢复激光', '关闭激光', 'lidar'),
            ('超声波雷达', '恢复超声', '关闭超声', 'ultrasonic'),
            ('相机', '恢复相机', '关闭相机', 'camera'),
            ('RTK定位', '恢复RTK', '中断RTK', 'rtk'),
        )
        for row, (label, enable_text, disable_text, target) in enumerate(rows):
            layout.addWidget(QLabel(label), row, 0)
            enable = QPushButton(enable_text)
            enable.clicked.connect(
                lambda _checked=False, name=target: self.node.inject_switch(
                    name, True
                )
            )
            disable = QPushButton(disable_text)
            disable.clicked.connect(
                lambda _checked=False, name=target: self.node.inject_switch(
                    name, False
                )
            )
            layout.addWidget(enable, row, 1)
            layout.addWidget(disable, row, 2)
            self.sensor_injection_buttons.extend((enable, disable))
        return group

    def _safety_injection_group(self):
        group = QGroupBox('安全联锁注入')
        layout = QGridLayout(group)
        layout.setVerticalSpacing(8)
        danger_panel = QWidget()
        danger_panel.setObjectName('dangerPanel')
        danger_layout = QVBoxLayout(danger_panel)
        danger_layout.setContentsMargins(8, 6, 8, 6)
        warning = QLabel('安全触发会中止当前任务；解除输入后仍需复位安全锁存。')
        warning.setObjectName('dangerNote')
        warning.setWordWrap(True)
        self.safety_ack = QCheckBox('我了解安全注入会中止当前任务')
        self.safety_trigger_buttons = []
        danger_layout.addWidget(warning)
        danger_layout.addWidget(self.safety_ack)
        layout.addWidget(danger_panel, 0, 0, 1, 3)
        rows = (
            ('急停', 'emergency_stop'),
            ('碰撞', 'bumper'),
            ('抬起', 'lifted'),
            ('倾倒', 'tilted'),
        )
        for row, (label, target) in enumerate(rows, start=1):
            layout.addWidget(QLabel(label), row, 0)
            trigger = QPushButton(f'触发{label}')
            trigger.setObjectName('warning')
            trigger.setEnabled(False)
            trigger.clicked.connect(
                lambda _checked=False, name=target: (
                    self.node.publish_safety_input(name, True)
                )
            )
            clear = QPushButton(f'解除{label}')
            clear.clicked.connect(
                lambda _checked=False, name=target: (
                    self.node.publish_safety_input(name, False)
                )
            )
            self.safety_trigger_buttons.append(trigger)
            layout.addWidget(trigger, row, 1)
            layout.addWidget(clear, row, 2)
        self.safety_ack.toggled.connect(self.set_safety_injection_enabled)
        return group

    def _reset_injection_group(self):
        group = QGroupBox('复位操作')
        layout = QHBoxLayout(group)
        reset_safety = QPushButton('复位安全锁存')
        reset_safety.clicked.connect(
            lambda: self.node.reset_injection('reset_safety')
        )
        reset_simulation = QPushButton('复位二维仿真')
        reset_simulation.clicked.connect(
            lambda: self.node.reset_injection('reset_simulation')
        )
        layout.addWidget(reset_safety)
        layout.addWidget(reset_simulation)
        return group

    def request_coverage_plan(self):
        self.node.request_coverage_plan({
            'min_x': self.plan_min_x.value(),
            'min_y': self.plan_min_y.value(),
            'max_x': self.plan_max_x.value(),
            'max_y': self.plan_max_y.value(),
            'cutting_width': self.plan_cutting_width.value(),
            'overlap_ratio': self.plan_overlap.value() / 100.0,
            'safety_margin': self.plan_safety_margin.value(),
            'sweep_angle': self.plan_sweep_angle.value(),
        })

    def apply_battery_preset(self, percentage):
        self.injected_battery.setValue(percentage)
        self.node.inject_battery(percentage)

    def set_safety_injection_enabled(self, enabled):
        for button in self.safety_trigger_buttons:
            button.setEnabled(enabled)

    def apply_preset(self, label):
        request = MISSION_PRESETS[label]
        self.lawn_id.setText(request.lawn_id)
        self.target_coverage.setValue(request.target_coverage_ratio * 100.0)
        self.cutting_width.setValue(request.cutting_width)
        self.overlap.setValue(request.overlap_ratio * 100.0)
        self.edge_pass.setChecked(request.include_edge_pass)
        self.recharge.setChecked(request.enable_recharge)

    def start_mission(self):
        request = MowingMissionRequest(
            lawn_id=self.lawn_id.text(),
            target_coverage_ratio=self.target_coverage.value() / 100.0,
            cutting_width=self.cutting_width.value(),
            overlap_ratio=self.overlap.value() / 100.0,
            include_edge_pass=self.edge_pass.isChecked(),
            enable_recharge=self.recharge.isChecked(),
        )
        self.node.send_mission(request)

    def refresh(self):
        self._refresh_scenario_status(time.monotonic())
        current = self.node.snapshot()
        self.model_value.setText(
            f"{current['model_name']} ({current['product_profile']})"
        )
        self.hardware_value.setText(current['hardware_summary'])
        profile = current['product_profile']
        if (
            not self.detected_hardware_profile
            and profile in {
                item['id'] for item in HARDWARE_PROFILES.values()
            }
        ):
            self.select_detected_hardware_profile(profile)
        if (
            profile not in ('', '等待硬件状态', 'generic')
            and profile != self.applied_hardware_profile
            and current['cutting_width_hardware'] > 0.0
        ):
            width = current['cutting_width_hardware']
            self.cutting_width.setValue(width)
            self.plan_cutting_width.setValue(width)
            self.applied_hardware_profile = profile
            self.node.log(f'已应用 {profile} 任务刀盘宽度 {width:.2f} m')
        self.state_value.setText(state_label(current['state']))
        self.task_id_value.setText(current['task_id'])
        self.lawn_id_value.setText(current['lawn_id'])
        self.segment_value.setText(
            f"{current['current_segment']} / {current['total_segments']}"
        )
        self.operation_count_value.setText(
            f"暂停 {current['pause_count']} / 返充 {current['return_count']}"
        )
        self.navigation_value.setText(
            f"{current['navigation_state']} / "
            f"{current['navigation_backend']} / "
            f"重规划 {current['replan_count']} / "
            f"恢复 {current['recovery_count']} / "
            f"停车 {current['obstacle_stop_count']} / "
            f"阻塞 {current['blocked_duration']:.1f}s / "
            f"跳段 {current['skipped_segment_count']}"
        )
        self.safety_value.setText(current['safety'])
        self.proximity_value.setText(current['proximity'])
        self.blade_value.setText(
            '已开启' if current['blade_requested'] else '已关闭'
        )
        self.message_value.setText(current['message'])
        self.coverage_bar.setValue(round(current['coverage'] * 100.0))
        self.battery_bar.setValue(round(current['battery'] * 100.0))
        voice_text = (
            f"{current['voice_state']} / {current['voice_backend']} / "
            f"队列 {current['voice_queue']} / "
            f"当前 {current['voice_event']}"
        )
        if current['voice_error']:
            voice_text += f" / 降级：{current['voice_error']}"
        self.voice_status_value.setText(voice_text)
        self.voice_enable_button.setEnabled(not current['voice_enabled'])
        self.voice_mute_button.setEnabled(current['voice_enabled'])
        self.voice_test_button.setEnabled(current['voice_enabled'])
        self.voice_stop_button.setEnabled(current['voice_enabled'])
        active = current['active']
        paused = current['state'] == 'PAUSED'
        self.start_button.setEnabled(not active)
        self.pause_button.setEnabled(active and not paused)
        self.resume_button.setEnabled(active and paused)
        self.cancel_button.setEnabled(active)
        self.replan_button.setEnabled(
            active and current['navigation_backend'] == 'nav2'
        )
        self.skip_button.setEnabled(active)
        received_log = False
        while True:
            try:
                self.event_log.appendPlainText(self.node.events.get_nowait())
                received_log = True
            except queue.Empty:
                break
        if received_log and self.auto_scroll_log.isChecked():
            scrollbar = self.event_log.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())

    def closeEvent(self, event):
        if self.scenario_sequence.active:
            self.cancel_scenario()
        super().closeEvent(event)

    @staticmethod
    def _style():
        return """
            QMainWindow, QWidget#central {
                background: #f4f7fb; color: #172033;
            }
            QWidget { color: #172033; }
            QWidget#brandHeader {
                background: #ffffff; border: 1px solid #d8e1ec;
                border-radius: 10px;
            }
            QLabel#brandLogo { background: transparent; border: none; }
            QTabWidget::pane {
                border: 1px solid #cbd5e1; border-radius: 8px;
                background: #ffffff;
            }
            QScrollArea#tabScroll {
                background: transparent; border: none;
            }
            QScrollArea#tabScroll > QWidget > QWidget {
                background: #ffffff;
            }
            QTabBar::tab {
                background: #e7edf5; color: #475569;
                border: 1px solid #cbd5e1; border-bottom: none;
                border-top-left-radius: 6px; border-top-right-radius: 6px;
                min-width: 110px; padding: 8px 16px;
            }
            QTabBar::tab:selected {
                background: #ffffff; color: #0284c7; font-weight: 700;
            }
            QGroupBox {
                background: #ffffff; border: 1px solid #cbd5e1;
                border-radius: 8px;
                margin-top: 10px; padding: 10px; font-weight: 600;
            }
            QGroupBox::title {
                subcontrol-origin: margin; left: 12px;
                color: #334155;
            }
            QLabel#title { font-size: 24px; font-weight: 700; color: #0284c7; }
            QLabel#subtitle, QLabel#footer { color: #64748b; }
            QWidget#dangerPanel {
                background: #fff1f1; border: 1px solid #fecaca;
                border-radius: 5px;
            }
            QLabel#dangerNote {
                color: #9f1d1d; background: transparent; border: none;
            }
            QLabel#logPath { color: #475569; font-size: 11px; }
            QLabel#hardwareNote { color: #9a6700; }
            QLabel#scenarioStatus { color: #0369a1; font-weight: 600; }
            QLineEdit, QComboBox, QDoubleSpinBox, QPlainTextEdit {
                background: #f8fafc; color: #172033;
                border: 1px solid #b8c5d5;
                border-radius: 5px; padding: 6px;
            }
            QPlainTextEdit#logMonitor {
                font-family: monospace; font-size: 12px;
                background: #f8fafc;
            }
            QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus,
            QPlainTextEdit:focus { border-color: #0284c7; }
            QPushButton {
                background: #ffffff; color: #243247;
                border: 1px solid #94a3b8;
                border-radius: 5px; padding: 8px;
            }
            QPushButton:hover { background: #eaf5fb; border-color: #0284c7; }
            QPushButton:pressed { background: #dbeef8; }
            QPushButton:disabled {
                color: #94a3b8; background: #eef2f7; border-color: #d7dee8;
            }
            QPushButton#primary {
                background: #3f7d16; color: #ffffff; border-color: #356a12;
            }
            QPushButton#primary:hover { background: #4d941d; }
            QPushButton#warning {
                background: #b42323; color: #ffffff; border-color: #941b1b;
            }
            QPushButton#warning:hover { background: #c82b2b; }
            QPushButton#warning:disabled {
                color: #94a3b8; background: #eef2f7; border-color: #d7dee8;
            }
            QProgressBar {
                color: #172033; border: 1px solid #b8c5d5;
                border-radius: 5px; text-align: center; background: #f8fafc;
            }
            QProgressBar::chunk { background: #65a30d; border-radius: 4px; }
        """


def main(args=None):
    rclpy.init(args=args)
    node = MowerTaskNode()
    executor = MultiThreadedExecutor(num_threads=3)
    executor.add_node(node)
    spin_thread = threading.Thread(target=executor.spin, daemon=True)
    spin_thread.start()

    app = QApplication([])
    signal.signal(signal.SIGINT, lambda *_: app.quit())
    signal.signal(signal.SIGTERM, lambda *_: app.quit())
    window = MowerTaskWindow(node)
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

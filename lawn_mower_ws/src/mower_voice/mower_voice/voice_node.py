"""ROS 2 voice event observer, scheduler and local playback worker."""

from dataclasses import replace
import os
import threading
import time

from ament_index_python.packages import get_package_share_directory
from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from mower_interfaces.msg import (
    MissionStatus,
    ProximityStatus,
    SafetyStatus,
    VoiceEvent,
    VoiceStatus,
)
import rclpy
from rcl_interfaces.msg import SetParametersResult
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import BatteryState
from std_msgs.msg import Bool
from std_srvs.srv import SetBool, Trigger

from .backends import LogBackend, create_backend
from .events import VoiceEventEngine, make_event
from .scheduler import VoiceScheduler


class MowerVoiceNode(Node):
    """Observe mower status without participating in control decisions."""

    def __init__(self):
        super().__init__('mower_voice')
        self._declare_parameters()
        self._validate_parameters()
        self.enabled = bool(self.get_parameter('enabled').value)
        self.minimum_gap = float(
            self.get_parameter('minimum_gap_sec').value
        )
        self.started_at = time.monotonic()
        self.startup_grace = float(
            self.get_parameter('startup_grace_sec').value
        )
        self.engine = VoiceEventEngine(
            low_battery_threshold=float(
                self.get_parameter('low_battery_threshold').value
            ),
            critical_battery_threshold=float(
                self.get_parameter('critical_battery_threshold').value
            ),
            recharge_reset_threshold=float(
                self.get_parameter('recharge_reset_threshold').value
            ),
            obstacle_clear_stable_sec=float(
                self.get_parameter('obstacle_clear_stable_sec').value
            ),
        )
        self.scheduler = VoiceScheduler(
            int(self.get_parameter('queue_size').value)
        )
        assets = str(self.get_parameter('asset_directory').value)
        if not assets:
            assets = os.path.join(
                get_package_share_directory('mower_voice'),
                'assets',
                str(self.get_parameter('language').value),
            )
        self.asset_directory = assets
        self.cooldown_overrides = {
            'obstacle': float(
                self.get_parameter('obstacle_cooldown_sec').value
            ),
            'safety': float(
                self.get_parameter('safety_cooldown_sec').value
            ),
            'test': float(
                self.get_parameter('test_cooldown_sec').value
            ),
        }
        requested_backend = str(self.get_parameter('backend').value)
        self.backend, degradation = create_backend(
            requested_backend,
            assets,
            str(self.get_parameter('player_command').value),
            float(self.get_parameter('volume').value),
            self.get_logger(),
        )
        self.requested_backend = requested_backend
        self.degraded = bool(degradation)
        self.last_error = degradation
        if degradation:
            self.get_logger().warning(
                f'voice backend degraded to log: {degradation}'
            )

        self.played_count = 0
        self.dropped_count = 0
        self.current_event_id = ''
        self.condition = threading.Condition()
        self.current_stop = threading.Event()
        self.shutdown_event = threading.Event()

        latched_qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.event_pub = self.create_publisher(
            VoiceEvent, '/mower/voice/event', 20
        )
        self.status_pub = self.create_publisher(
            VoiceStatus, '/mower/voice/status', latched_qos
        )
        self.diagnostics_pub = self.create_publisher(
            DiagnosticArray, '/diagnostics', 10
        )
        self.create_subscription(
            MissionStatus,
            '/mower/mission_status',
            self._on_mission,
            latched_qos,
        )
        self.create_subscription(
            SafetyStatus, '/mower/safety_status', self._on_safety, 10
        )
        self.create_subscription(
            ProximityStatus,
            '/mower/proximity_status',
            self._on_proximity,
            10,
        )
        self.create_subscription(
            BatteryState, '/battery_state', self._on_battery, 10
        )
        self.create_subscription(
            Bool, '/mower/charging', self._on_charging, 10
        )
        self.create_service(
            SetBool, '/mower/voice/set_enabled', self._set_enabled
        )
        self.create_service(
            Trigger, '/mower/voice/test', self._test_voice
        )
        self.create_service(
            Trigger, '/mower/voice/stop', self._stop_voice
        )
        self.add_on_set_parameters_callback(self._on_parameters)
        self.create_timer(1.0, self._publish_diagnostics)

        self.worker = threading.Thread(
            target=self._playback_loop,
            name='mower-voice-playback',
            daemon=True,
        )
        self.worker.start()
        self._publish_status()
        self.get_logger().info(
            f'Mower voice ready: requested={requested_backend}, '
            f'active={self.backend.name}, enabled={self.enabled}'
        )

    def _declare_parameters(self):
        defaults = {
            'enabled': True,
            'backend': 'wav',
            'language': 'zh-CN',
            'volume': 0.80,
            'queue_size': 20,
            'minimum_gap_sec': 0.40,
            'startup_grace_sec': 1.0,
            'obstacle_clear_stable_sec': 0.50,
            'obstacle_cooldown_sec': 15.0,
            'safety_cooldown_sec': 10.0,
            'test_cooldown_sec': 2.0,
            'low_battery_threshold': 0.20,
            'critical_battery_threshold': 0.05,
            'recharge_reset_threshold': 0.80,
            'player_command': 'paplay',
            'asset_directory': '',
        }
        for name, value in defaults.items():
            self.declare_parameter(name, value)

    def _validate_parameters(self):
        volume = float(self.get_parameter('volume').value)
        queue_size = int(self.get_parameter('queue_size').value)
        minimum_gap = float(
            self.get_parameter('minimum_gap_sec').value
        )
        startup_grace = float(
            self.get_parameter('startup_grace_sec').value
        )
        cooldowns = (
            float(self.get_parameter(name).value)
            for name in (
                'obstacle_cooldown_sec',
                'safety_cooldown_sec',
                'test_cooldown_sec',
            )
        )
        if not 0.0 <= volume <= 1.0:
            raise ValueError('voice volume must be in [0, 1]')
        if queue_size <= 0:
            raise ValueError('voice queue_size must be positive')
        if minimum_gap < 0.0:
            raise ValueError('minimum_gap_sec cannot be negative')
        if startup_grace < 0.0:
            raise ValueError('startup_grace_sec cannot be negative')
        if any(value < 0.0 for value in cooldowns):
            raise ValueError('voice cooldowns cannot be negative')

    def _on_mission(self, message):
        self._accept_events(
            self.engine.on_mission(message.task_id, message.state)
        )

    def _on_safety(self, message):
        self._accept_events(self.engine.on_safety(
            message.emergency_stop,
            message.bumper,
            message.lifted,
            message.tilted,
        ))

    def _on_proximity(self, message):
        if (
            str(message.state).strip().upper() == 'STALE'
            and time.monotonic() - self.started_at < self.startup_grace
        ):
            return
        self._accept_events(self.engine.on_proximity(message.state))

    def _on_battery(self, message):
        self._accept_events(self.engine.on_battery(message.percentage))

    def _on_charging(self, message):
        self._accept_events(self.engine.on_charging(message.data))

    def _accept_events(self, events):
        accepted = 0
        for event in events:
            if event.event_id == 'voice_test':
                cooldown = self.cooldown_overrides['test']
            elif event.category == 'safety':
                cooldown = self.cooldown_overrides['safety']
            elif event.category in {'obstacle', 'sensor'}:
                cooldown = self.cooldown_overrides['obstacle']
            else:
                cooldown = event.cooldown_sec
            event = replace(event, cooldown_sec=cooldown)
            self._publish_event(event)
            with self.condition:
                if not self.enabled:
                    self.dropped_count += 1
                else:
                    submission = self.scheduler.submit(event)
                    if submission.accepted:
                        accepted += 1
                        self.dropped_count += submission.evicted
                        if submission.preempt:
                            self.current_stop.set()
                            self.backend.stop()
                        self.condition.notify_all()
                    else:
                        self.dropped_count += 1
            self._publish_status()
        return accepted

    def _publish_event(self, event):
        message = VoiceEvent()
        message.stamp = self.get_clock().now().to_msg()
        message.event_id = event.event_id
        message.category = event.category
        message.priority = event.priority
        message.text = event.text
        message.dedupe_key = event.dedupe_key
        message.interrupt = event.interrupt
        self.event_pub.publish(message)

    def _playback_loop(self):
        while not self.shutdown_event.is_set():
            with self.condition:
                self.condition.wait_for(
                    lambda: (
                        self.shutdown_event.is_set()
                        or (self.enabled and self.scheduler.queue_length > 0)
                    ),
                    timeout=0.5,
                )
                if self.shutdown_event.is_set():
                    return
                event, expired = self.scheduler.pop_next()
                self.dropped_count += expired
                if event is None:
                    continue
                self.current_event_id = event.event_id
                self.current_stop.clear()
            self._publish_status()
            result = self.backend.play(event, self.current_stop)
            with self.condition:
                self.scheduler.complete_current()
                self.current_event_id = ''
                if result.completed:
                    self.played_count += 1
                elif result.interrupted:
                    self.dropped_count += 1
                else:
                    self._degrade_runtime(result.error)
                    self.dropped_count += 1
            self._publish_status()
            self.shutdown_event.wait(self.minimum_gap)

    def _degrade_runtime(self, error):
        self.last_error = error or 'unknown audio backend error'
        self.degraded = True
        self.backend.stop()
        self.backend = LogBackend(self.get_logger())
        self.get_logger().warning(
            f'voice playback degraded to log: {self.last_error}'
        )

    def _set_enabled(self, request, response):
        self.enabled = bool(request.data)
        if not self.enabled:
            with self.condition:
                self.dropped_count += self.scheduler.clear()
                self.current_stop.set()
                self.backend.stop()
        else:
            with self.condition:
                self.condition.notify_all()
        self._publish_status()
        response.success = True
        state = 'enabled' if self.enabled else 'muted'
        response.message = f'voice announcements {state}'
        return response

    def _test_voice(self, request, response):
        del request
        if not self.enabled:
            response.success = False
            response.message = 'voice announcements are muted'
            return response
        response.success = bool(
            self._accept_events((make_event('voice_test'),))
        )
        response.message = (
            'voice test queued'
            if response.success else 'voice test suppressed by scheduler'
        )
        return response

    def _stop_voice(self, request, response):
        del request
        with self.condition:
            cleared = self.scheduler.clear()
            self.dropped_count += cleared
            self.current_stop.set()
            self.backend.stop()
        self._publish_status()
        response.success = True
        response.message = f'voice stopped; cleared {cleared} queued events'
        return response

    def _on_parameters(self, parameters):
        for parameter in parameters:
            if parameter.name == 'volume':
                value = float(parameter.value)
                if not 0.0 <= value <= 1.0:
                    return SetParametersResult(
                        successful=False,
                        reason='volume must be in [0, 1]',
                    )
                self.backend.set_volume(value)
        return SetParametersResult(successful=True)

    def _state(self):
        if not self.enabled:
            return 'MUTED'
        if self.current_event_id:
            return 'PLAYING'
        if self.degraded:
            return 'DEGRADED'
        return 'IDLE'

    def _publish_status(self):
        message = VoiceStatus()
        message.stamp = self.get_clock().now().to_msg()
        message.enabled = self.enabled
        message.state = self._state()
        message.backend = self.backend.name
        message.current_event_id = self.current_event_id
        with self.condition:
            message.queue_size = self.scheduler.queue_length
        message.played_count = self.played_count
        message.dropped_count = self.dropped_count
        message.last_error = self.last_error
        self.status_pub.publish(message)

    def _publish_diagnostics(self):
        status = DiagnosticStatus()
        status.name = 'mower/voice'
        status.hardware_id = 'offline_voice'
        if self.degraded:
            status.level = DiagnosticStatus.WARN
            status.message = 'audio backend degraded to log'
        else:
            status.level = DiagnosticStatus.OK
            status.message = self._state().lower()
        status.values = [
            KeyValue(key='requested_backend', value=self.requested_backend),
            KeyValue(key='active_backend', value=self.backend.name),
            KeyValue(key='asset_directory', value=self.asset_directory),
            KeyValue(
                key='player_available',
                value=str(
                    bool(getattr(self.backend, 'player_path', None))
                ).lower(),
            ),
            KeyValue(
                key='audio_device_available',
                value='not_required' if self.backend.name == 'log' else 'true',
            ),
            KeyValue(key='enabled', value=str(self.enabled).lower()),
            KeyValue(key='current_event', value=self.current_event_id),
            KeyValue(
                key='queue_size', value=str(self.scheduler.queue_length)
            ),
            KeyValue(key='played_count', value=str(self.played_count)),
            KeyValue(key='dropped_count', value=str(self.dropped_count)),
            KeyValue(key='last_error', value=self.last_error),
        ]
        array = DiagnosticArray()
        array.header.stamp = self.get_clock().now().to_msg()
        array.status = [status]
        self.diagnostics_pub.publish(array)

    def destroy_node(self):
        self.shutdown_event.set()
        self.current_stop.set()
        self.backend.stop()
        with self.condition:
            self.condition.notify_all()
        if self.worker.is_alive():
            self.worker.join(timeout=2.0)
        return super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = MowerVoiceNode()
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

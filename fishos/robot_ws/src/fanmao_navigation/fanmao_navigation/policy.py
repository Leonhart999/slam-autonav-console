"""ROS-independent dead-man control policy. All times here are monotonic."""
import math
import secrets

COMMAND_TIMEOUT = 0.30
SENSOR_TIMEOUT = 0.60
MAX_LINEAR = 0.10
MAX_ANGULAR = 0.40
MIN_CLEARANCE = 0.10


class TeleopPolicy:
    def __init__(self):
        self.session = None
        self.sequence = -1
        self.last_command = 0.0
        self.linear = self.angular = 0.0
        self.reason = '遥控未启用'

    def arm(self, now, health_error):
        if health_error:
            raise ValueError(health_error)
        self.session = secrets.token_hex(16)
        self.sequence = -1
        self.last_command = now
        self.linear = self.angular = 0.0
        self.reason = ''
        return self.session

    def stop(self, reason='已停止遥控，请重新启用'):
        self.session = None
        self.linear = self.angular = 0.0
        self.reason = reason

    def command(self, data, now, received_at, wall_now):
        # Commands from a revoked lease cannot revive motion after a stop.
        if not self.session or data.get('session') != self.session:
            return False
        try:
            sequence = data['sequence']
            if type(sequence) is not int or sequence <= self.sequence:
                return False
            values = [data['linear'], data['angular'], data['sentAt']]
            if any(type(v) not in (int, float) or not math.isfinite(v) for v in values):
                raise ValueError('遥控参数必须为有限数值')
            linear, angular, sent_at = values
            if now - received_at > COMMAND_TIMEOUT or not -0.1 <= wall_now - sent_at / 1000 <= COMMAND_TIMEOUT:
                raise ValueError('遥控指令已过期')
            if abs(linear) > MAX_LINEAR or abs(angular) > MAX_ANGULAR:
                raise ValueError('遥控速度超过限制')
        except (KeyError, TypeError, ValueError) as exc:
            self.stop(str(exc))
            raise ValueError(str(exc)) from exc
        self.sequence, self.last_command = sequence, now
        self.linear, self.angular = float(linear), float(angular)
        return True

    def tick(self, now, health_error):
        if self.session:
            if health_error:
                self.stop(health_error)
            elif now - self.last_command > COMMAND_TIMEOUT:
                self.stop('遥控心跳中断，已锁定输出')
        return self.linear, self.angular

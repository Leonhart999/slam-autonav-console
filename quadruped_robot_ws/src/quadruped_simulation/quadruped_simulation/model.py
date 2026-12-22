"""Pure deterministic plant shared by the ROS node and scenario tests."""

from dataclasses import dataclass, field
import math
from typing import Dict, Mapping

from quadruped_control.posture import JOINT_NAMES


LEGS = ("front_left", "front_right", "rear_left", "rear_right")


@dataclass(frozen=True)
class Fault:
    fault_type: str = "none"
    value: float = 0.0


@dataclass(frozen=True)
class Motion:
    linear_x: float = 0.0
    linear_y: float = 0.0
    angular_z: float = 0.0
    active: bool = False


@dataclass
class SilState:
    positions: Dict[str, float] = field(
        default_factory=lambda: {name: 0.0 for name in JOINT_NAMES}
    )
    velocities: Dict[str, float] = field(
        default_factory=lambda: {name: 0.0 for name in JOINT_NAMES}
    )
    contacts: Dict[str, bool] = field(
        default_factory=lambda: {name: True for name in LEGS}
    )
    roll_deg: float = 0.0
    pitch_deg: float = 0.0
    imu_available: bool = True
    x: float = 0.0
    y: float = 0.0
    yaw: float = 0.0


class QuadrupedSilModel:
    def __init__(self, response_rate=10.0):
        if response_rate <= 0.0:
            raise ValueError("response_rate must be positive")
        self.response_rate = float(response_rate)
        self.state = SilState()

    def step(self, dt, commands, contacts=None, motion=Motion(), fault=Fault()):
        if dt <= 0.0:
            raise ValueError("dt must be positive")
        gain = min(1.0, self.response_rate * dt)
        freeze = fault.fault_type == "joint_command_freeze"
        for name in JOINT_NAMES:
            current = self.state.positions[name]
            target = current if freeze else float(commands.get(name, current))
            if not math.isfinite(target):
                target = current
            updated = current + gain * (target - current)
            self.state.positions[name] = updated
            self.state.velocities[name] = (updated - current) / dt

        roll_target = fault.value if fault.fault_type == "imu_roll_deg" else 0.0
        pitch_target = fault.value if fault.fault_type == "imu_pitch_deg" else 0.0
        sensor_gain = min(1.0, 10.0 * dt)
        self.state.roll_deg += sensor_gain * (roll_target - self.state.roll_deg)
        self.state.pitch_deg += sensor_gain * (pitch_target - self.state.pitch_deg)
        self.state.imu_available = fault.fault_type != "imu_dropout"

        requested_contacts = contacts or {name: True for name in LEGS}
        for leg in LEGS:
            active = bool(requested_contacts.get(leg, True))
            if fault.fault_type in {f"{leg}_contact_loss", "all_contact_loss"}:
                active = False
            self.state.contacts[leg] = active

        if motion.active and all(
            math.isfinite(v) for v in (motion.linear_x, motion.linear_y, motion.angular_z)
        ):
            cosine, sine = math.cos(self.state.yaw), math.sin(self.state.yaw)
            self.state.x += (motion.linear_x * cosine - motion.linear_y * sine) * dt
            self.state.y += (motion.linear_x * sine + motion.linear_y * cosine) * dt
            self.state.yaw += motion.angular_z * dt
            self.state.yaw = math.atan2(math.sin(self.state.yaw), math.cos(self.state.yaw))
        return self.state


def quaternion_from_rpy(roll_deg, pitch_deg, yaw):
    roll, pitch = math.radians(roll_deg), math.radians(pitch_deg)
    cy, sy = math.cos(yaw / 2.0), math.sin(yaw / 2.0)
    cr, sr = math.cos(roll / 2.0), math.sin(roll / 2.0)
    cp, sp = math.cos(pitch / 2.0), math.sin(pitch / 2.0)
    return (
        sr * cp * cy - cr * sp * sy,
        cr * sp * cy + sr * cp * sy,
        cr * cp * sy - sr * sp * cy,
        cr * cp * cy + sr * sp * sy,
    )

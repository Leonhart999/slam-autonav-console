"""ROS-independent localization health evaluation."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class LocalizationDecision:
    """Result of evaluating the latest localization estimate."""

    localized: bool
    state: str
    data_age_sec: float
    position_variance: float
    yaw_variance: float


class LocalizationHealth:
    """Track localization covariance and freshness using monotonic seconds."""

    def __init__(
        self,
        pose_timeout_sec=1.0,
        max_position_variance=0.25,
        max_yaw_variance=0.20,
    ):
        if pose_timeout_sec <= 0.0:
            raise ValueError('pose_timeout_sec must be greater than zero')
        if max_position_variance <= 0.0 or max_yaw_variance <= 0.0:
            raise ValueError('variance limits must be greater than zero')
        self.pose_timeout_sec = float(pose_timeout_sec)
        self.max_position_variance = float(max_position_variance)
        self.max_yaw_variance = float(max_yaw_variance)
        self.last_pose_time = None
        self.position_variance = math.inf
        self.yaw_variance = math.inf

    def update(self, timestamp, covariance):
        """Store a pose timestamp and the largest planar variance."""
        if len(covariance) != 36:
            raise ValueError('pose covariance must contain 36 values')
        self.last_pose_time = float(timestamp)
        self.position_variance = max(
            float(covariance[0]),
            float(covariance[7]),
        )
        self.yaw_variance = float(covariance[35])

    def refresh(self, timestamp):
        """Refresh a previously established estimate from a live map TF."""
        if self.last_pose_time is None:
            return False
        self.last_pose_time = float(timestamp)
        return True

    def evaluate(self, timestamp, initialized=True):
        """Return the current localization health decision."""
        now = float(timestamp)
        if not initialized:
            return LocalizationDecision(
                False,
                'UNINITIALIZED',
                math.inf,
                self.position_variance,
                self.yaw_variance,
            )
        if self.last_pose_time is None:
            return LocalizationDecision(
                False,
                'INITIALIZING',
                math.inf,
                self.position_variance,
                self.yaw_variance,
            )
        age = now - self.last_pose_time
        if age < 0.0 or age > self.pose_timeout_sec:
            return LocalizationDecision(
                False,
                'STALE',
                age,
                self.position_variance,
                self.yaw_variance,
            )
        if (
            not math.isfinite(self.position_variance)
            or not math.isfinite(self.yaw_variance)
            or self.position_variance > self.max_position_variance
            or self.yaw_variance > self.max_yaw_variance
        ):
            return LocalizationDecision(
                False,
                'UNCERTAIN',
                age,
                self.position_variance,
                self.yaw_variance,
            )
        return LocalizationDecision(
            True,
            'LOCALIZED',
            age,
            self.position_variance,
            self.yaw_variance,
        )

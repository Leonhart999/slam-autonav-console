"""Pure state estimation classification rules."""

from dataclasses import dataclass


STABLE = 0
WARNING = 1
UNSTABLE = 2
FALLEN = 3
STALE = 4
STATE_NAMES = {
    STABLE: "STABLE", WARNING: "WARNING", UNSTABLE: "UNSTABLE",
    FALLEN: "FALLEN", STALE: "STALE",
}


@dataclass(frozen=True)
class Estimate:
    state: int
    state_name: str
    reason: str


def classify(
    roll_deg,
    pitch_deg,
    contact_count,
    imu_fresh=True,
    contacts_fresh=True,
    warning_deg=8.0,
    unstable_deg=15.0,
    fallen_deg=35.0,
):
    if not imu_fresh or not contacts_fresh:
        state, reason = STALE, "sensor data stale"
    else:
        tilt = max(abs(float(roll_deg)), abs(float(pitch_deg)))
        if tilt >= fallen_deg:
            state, reason = FALLEN, f"tilt {tilt:.1f}deg exceeds fallen threshold"
        elif tilt >= unstable_deg or int(contact_count) < 2:
            state, reason = UNSTABLE, "tilt or support polygon outside safe bound"
        elif tilt >= warning_deg or int(contact_count) == 2:
            state, reason = WARNING, "reduced stability margin"
        else:
            state, reason = STABLE, "posture and contact state stable"
    return Estimate(state, STATE_NAMES[state], reason)

"""Versioned 0.8.0 joint sets and standard postures."""

import math

LEG_PREFIXES = ("front_left", "front_right", "rear_left", "rear_right")
JOINT_NAMES = tuple(
    f"{leg}_{joint}"
    for leg in LEG_PREFIXES
    for joint in ("hip_abduction", "hip_flexion", "knee")
)

IDLE_POSTURE = {name: 0.0 for name in JOINT_NAMES}
STANDING_POSTURE = {
    name: (
        0.0 if name.endswith("hip_abduction")
        else 0.65 if name.endswith("hip_flexion")
        else -1.30
    )
    for name in JOINT_NAMES
}
LYING_POSTURE = {
    name: (
        0.0 if name.endswith("hip_abduction")
        else 1.05 if name.endswith("hip_flexion")
        else -2.10
    )
    for name in JOINT_NAMES
}
POSTURES = {
    "IDLE": IDLE_POSTURE,
    "STAND": STANDING_POSTURE,
    "LIE_DOWN": LYING_POSTURE,
}


def interpolate_posture(start, target, progress):
    if not 0.0 <= progress <= 1.0:
        raise ValueError("progress must be between 0 and 1")
    if set(start) != set(JOINT_NAMES) or set(target) != set(JOINT_NAMES):
        raise ValueError("posture must contain the complete 12-joint set")
    return {
        name: float(start[name]) + progress * (float(target[name]) - float(start[name]))
        for name in JOINT_NAMES
    }


def leg_vertical_reach(posture, leg="front_left", upper_leg=0.25, lower_leg=0.25):
    """Return the nominal hip-to-foot vertical reach for posture speed checks."""
    hip = float(posture[f"{leg}_hip_flexion"])
    knee = float(posture[f"{leg}_knee"])
    return upper_leg * math.cos(hip) + lower_leg * math.cos(hip + knee)

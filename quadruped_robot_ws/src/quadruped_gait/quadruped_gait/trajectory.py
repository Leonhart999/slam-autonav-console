"""Deterministic 12-joint targets and contacts for Walk and Trot."""

import math


LEGS = ("front_left", "front_right", "rear_left", "rear_right")
PHASE_OFFSETS = {
    "WALK": {"front_left": 0.0, "rear_right": 0.25, "front_right": 0.5, "rear_left": 0.75},
    "TROT": {"front_left": 0.0, "rear_right": 0.0, "front_right": 0.5, "rear_left": 0.5},
}


def gait_targets(gait, cycle_phase, speed=0.2, angular_z=0.0):
    gait = str(gait).upper()
    if gait not in PHASE_OFFSETS:
        raise ValueError("gait must be WALK or TROT")
    if not 0.0 <= cycle_phase < 1.0:
        raise ValueError("cycle_phase must be in [0, 1)")
    duty_factor = 0.80 if gait == "WALK" else 0.58
    if not math.isfinite(float(speed)) or not math.isfinite(float(angular_z)):
        raise ValueError("gait speed and angular velocity must be finite")
    amplitude = 0.12 + 0.20 * min(1.0, abs(float(speed)) / 0.5)
    turn = max(-1.0, min(1.0, float(angular_z)))
    targets = {}
    contacts = {}
    swing_legs = []
    for leg in LEGS:
        phase = (cycle_phase + PHASE_OFFSETS[gait][leg]) % 1.0
        stance = phase < duty_factor
        contacts[leg] = stance
        if stance:
            normalized = phase / duty_factor
            sweep = math.cos(math.pi * normalized)
            lift = 0.0
        else:
            swing_legs.append(leg)
            normalized = (phase - duty_factor) / (1.0 - duty_factor)
            sweep = -math.cos(math.pi * normalized)
            lift = math.sin(math.pi * normalized)
        if float(speed) < 0.0:
            sweep = -sweep
        side_sign = 1.0 if leg.endswith("left") else -1.0
        side_amplitude = amplitude * (1.0 - 0.45 * side_sign * turn)
        targets[f"{leg}_hip_abduction"] = 0.03 * side_sign * lift
        targets[f"{leg}_hip_flexion"] = 0.65 + side_amplitude * sweep
        targets[f"{leg}_knee"] = -1.30 + 0.40 * lift - 0.12 * sweep
    phase_name = "STANCE" if not swing_legs else "SWING_" + "_".join(swing_legs).upper()
    return targets, contacts, phase_name

"""Narrow, measured self-return mask for desktop distance/clearance checks.

Does not modify or republish /scan. Never discard a whole frame or smooth away
new obstacles: only returns inside both the configured angle and range match.
"""
from dataclasses import dataclass
import json
import math


@dataclass(frozen=True)
class SelfMask:
    center: float
    half_width: float
    minimum: float
    maximum: float

    def contains(self, angle, distance):
        delta = (math.degrees(angle) - self.center + 180) % 360 - 180
        return abs(delta) <= self.half_width and self.minimum <= distance <= self.maximum


def load_self_mask(path):
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or type(data.get('enabled')) is not bool:
        raise ValueError('enabled must be a boolean')
    if not data['enabled']:
        return None
    values = [data.get(key) for key in ('centerDegrees', 'halfWidthDegrees', 'minDistance', 'maxDistance')]
    if not all(type(v) in (int, float) and math.isfinite(v) for v in values):
        raise ValueError('mask bounds must be finite numbers')
    center, half_width, minimum, maximum = values
    if not (-180 <= center <= 180 and 0 < half_width <= 5 and 0 <= minimum < maximum <= .3):
        raise ValueError('self mask must be a narrow near-body region (half width <= 5 degrees, distance <= 0.3 m)')
    return SelfMask(*values)


def scan_distances(ranges, angle_min, angle_increment, range_min, range_max, mask=None):
    """Return (unmasked nearest, raw nearest, ignored count); None means no hit."""
    metadata = (angle_min, angle_increment, range_min, range_max)
    if not all(math.isfinite(v) for v in metadata) or angle_increment == 0 or not 0 <= range_min < range_max:
        return None, None, 0
    raw, kept, ignored = None, None, 0
    for index, distance in enumerate(ranges):
        if not math.isfinite(distance) or distance <= 0 or not range_min <= distance <= range_max:
            continue
        raw = distance if raw is None else min(raw, distance)
        if mask and mask.contains(angle_min + index * angle_increment, distance):
            ignored += 1
        else:
            kept = distance if kept is None else min(kept, distance)
    return kept, raw, ignored


def scan_view(ranges, angle_min, angle_increment, range_min, range_max, stamp_ms, mask=None):
    """Bounded raw point view in laser_frame; retain the nearest unmasked point."""
    if not all(math.isfinite(v) for v in (angle_min, angle_increment, range_min, range_max, stamp_ms)) or angle_increment == 0 or not 0 <= range_min < range_max:
        return None
    points, nearest, nearest_distance = [], None, math.inf
    stride = max(1, math.ceil(len(ranges) / 2048))
    closest_point = None
    for index, distance in enumerate(ranges):
        if not math.isfinite(distance) or distance <= 0 or not range_min <= distance <= range_max:
            continue
        angle = angle_min + index * angle_increment
        ignored = bool(mask and mask.contains(angle, distance))
        point = [round(distance * math.cos(angle), 5), round(distance * math.sin(angle), 5), ignored]
        if index % stride == 0:
            points.append(point)
        if not ignored and distance < nearest_distance:
            nearest_distance, closest_point = distance, point
    if closest_point is not None:
        if closest_point not in points: points.append(closest_point)
        nearest = points.index(closest_point)
    return dict(stampMs=stamp_ms, points=points, nearestIndex=nearest)

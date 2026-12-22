"""Pure helpers for mirroring Gazebo SDF terrain in RViz."""

from dataclasses import dataclass
import math
from pathlib import Path
from typing import Iterable
import xml.etree.ElementTree as ET


Pose = tuple[float, float, float, float, float, float, float]


@dataclass(frozen=True)
class TerrainPrimitive:
    """A world-frame box visual extracted from an SDF world."""

    name: str
    model_name: str
    position: tuple[float, float, float]
    orientation: tuple[float, float, float, float]
    size: tuple[float, float, float]
    color: tuple[float, float, float, float]


def _numbers(text: str | None, count: int, defaults: Iterable[float]) -> tuple[float, ...]:
    values = list(defaults)
    if text:
        parsed = [float(value) for value in text.split()]
        values[: min(len(parsed), count)] = parsed[:count]
    if len(values) != count:
        raise ValueError(f"expected {count} values, got {len(values)}")
    return tuple(values)


def quaternion_from_rpy(roll: float, pitch: float, yaw: float) -> tuple[float, float, float, float]:
    """Return an xyzw quaternion for SDF roll, pitch, yaw angles."""

    cr, sr = math.cos(roll / 2.0), math.sin(roll / 2.0)
    cp, sp = math.cos(pitch / 2.0), math.sin(pitch / 2.0)
    cy, sy = math.cos(yaw / 2.0), math.sin(yaw / 2.0)
    return (
        sr * cp * cy - cr * sp * sy,
        cr * sp * cy + sr * cp * sy,
        cr * cp * sy - sr * sp * cy,
        cr * cp * cy + sr * sp * sy,
    )


def _multiply_quaternion(
    left: tuple[float, float, float, float],
    right: tuple[float, float, float, float],
) -> tuple[float, float, float, float]:
    lx, ly, lz, lw = left
    rx, ry, rz, rw = right
    return (
        lw * rx + lx * rw + ly * rz - lz * ry,
        lw * ry - lx * rz + ly * rw + lz * rx,
        lw * rz + lx * ry - ly * rx + lz * rw,
        lw * rw - lx * rx - ly * ry - lz * rz,
    )


def _rotate_vector(
    quaternion: tuple[float, float, float, float],
    vector: tuple[float, float, float],
) -> tuple[float, float, float]:
    x, y, z, w = quaternion
    vx, vy, vz = vector
    tx = 2.0 * (y * vz - z * vy)
    ty = 2.0 * (z * vx - x * vz)
    tz = 2.0 * (x * vy - y * vx)
    return (
        vx + w * tx + (y * tz - z * ty),
        vy + w * ty + (z * tx - x * tz),
        vz + w * tz + (x * ty - y * tx),
    )


def _pose(element: ET.Element | None) -> Pose:
    xyzrpy = _numbers(
        element.findtext("pose") if element is not None else None,
        6,
        (0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    )
    return (*xyzrpy[:3], *quaternion_from_rpy(*xyzrpy[3:]))


def _compose(parent: Pose, child: Pose) -> Pose:
    parent_position = parent[:3]
    parent_orientation = parent[3:]
    child_position = _rotate_vector(parent_orientation, child[:3])
    return (
        parent_position[0] + child_position[0],
        parent_position[1] + child_position[1],
        parent_position[2] + child_position[2],
        *_multiply_quaternion(parent_orientation, child[3:]),
    )


def load_box_visuals(world_file: str | Path) -> list[TerrainPrimitive]:
    """Load static SDF box visuals and resolve their poses into the world frame."""

    root = ET.parse(world_file).getroot()
    world = root.find("world")
    if world is None:
        raise ValueError(f"SDF world element missing in {world_file}")

    primitives = []
    for model in world.findall("model"):
        if (model.findtext("static") or "").strip().lower() != "true":
            continue
        model_name = model.get("name", "terrain")
        model_pose = _pose(model)
        for link in model.findall("link"):
            link_pose = _compose(model_pose, _pose(link))
            for visual in link.findall("visual"):
                size_text = visual.findtext("geometry/box/size")
                if size_text is None:
                    continue
                world_pose = _compose(link_pose, _pose(visual))
                color_text = (
                    visual.findtext("material/diffuse")
                    or visual.findtext("material/ambient")
                )
                color = _numbers(color_text, 4, (0.55, 0.58, 0.62, 1.0))
                primitives.append(TerrainPrimitive(
                    name=f"{model_name}/{visual.get('name', 'visual')}",
                    model_name=model_name,
                    position=world_pose[:3],
                    orientation=world_pose[3:],
                    size=_numbers(size_text, 3, (1.0, 1.0, 1.0)),
                    color=color,
                ))
    return primitives

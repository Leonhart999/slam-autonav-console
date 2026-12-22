#!/usr/bin/env python3
"""Generate the release-controlled Warehouse V2 navigation map."""

from datetime import date
import hashlib
from pathlib import Path
import sys


PACKAGE_ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = PACKAGE_ROOT.parent
sys.path.insert(
    0, str(SOURCE_ROOT / 'warehouse_robot_visualization')
)

from warehouse_robot_visualization.warehouse_layout import (  # noqa: E402
    MAP_ORIGIN_X,
    MAP_ORIGIN_Y,
    MAP_RESOLUTION,
    PRODUCT_BRAND,
    build_occupancy_data,
    grid_size,
)


def write_assets(output_directory=None):
    """Write PGM/YAML metadata and return the PGM checksum."""
    output = Path(output_directory or PACKAGE_ROOT / 'maps' / 'warehouse_v2')
    output.mkdir(parents=True, exist_ok=True)
    width, height = grid_size()
    occupancy = build_occupancy_data(scenario_name='normal_operation')

    # ROS occupancy grids start at the lower-left; PGM rows start at the top.
    pixels = bytearray()
    for row in reversed(range(height)):
        offset = row * width
        pixels.extend(
            0 if occupancy[offset + column] >= 50 else 254
            for column in range(width)
        )
    pgm = b'P5\n%d %d\n255\n' % (width, height) + bytes(pixels)
    pgm_path = output / 'warehouse_v2.pgm'
    pgm_path.write_bytes(pgm)

    yaml_text = (
        'image: warehouse_v2.pgm\n'
        'mode: trinary\n'
        f'resolution: {MAP_RESOLUTION}\n'
        f'origin: [{MAP_ORIGIN_X}, {MAP_ORIGIN_Y}, 0.0]\n'
        'negate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.25\n'
    )
    yaml_path = output / 'warehouse_v2.yaml'
    yaml_path.write_text(yaml_text, encoding='utf-8')

    pgm_checksum = hashlib.sha256(pgm).hexdigest()
    metadata = (
        'map_id: WAREHOUSE_V2\n'
        'map_version: 2.0.0\n'
        f'generated_on: {date.today().isoformat()}\n'
        f'owner: {PRODUCT_BRAND}\n'
        'frame_id: map\n'
        f'width_cells: {width}\nheight_cells: {height}\n'
        f'checksum_sha256: {pgm_checksum}\n'
        'source: warehouse_robot_visualization.warehouse_layout\n'
    )
    (output / 'metadata.yaml').write_text(metadata, encoding='utf-8')

    checksums = []
    for name in ('warehouse_v2.pgm', 'warehouse_v2.yaml', 'metadata.yaml'):
        digest = hashlib.sha256((output / name).read_bytes()).hexdigest()
        checksums.append(f'{digest}  {name}')
    (output / 'checksums.sha256').write_text(
        '\n'.join(checksums) + '\n', encoding='utf-8'
    )
    return pgm_checksum


if __name__ == '__main__':
    print(write_assets())

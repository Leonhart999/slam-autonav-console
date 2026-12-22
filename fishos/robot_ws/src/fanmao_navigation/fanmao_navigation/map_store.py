"""Immutable occupancy snapshots, PNG preview and Nav2-compatible trinary export."""
import base64
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import struct
import time
import zlib

MAX_CELLS = 4_000_000


@dataclass(frozen=True)
class Snapshot:
    width: int
    height: int
    resolution: float
    x: float
    y: float
    yaw: float
    cells: bytes  # -1 is encoded as 255

    def validate(self):
        if not (0 < self.width * self.height <= MAX_CELLS and self.width > 0 and self.height > 0):
            raise ValueError('地图尺寸无效或超过 400 万栅格限制')
        if len(self.cells) != self.width * self.height:
            raise ValueError('地图数据与尺寸不匹配')
        if not all(math.isfinite(v) for v in (self.resolution, self.x, self.y, self.yaw)) or self.resolution <= 0:
            raise ValueError('地图分辨率或原点无效')
        if any(100 < c < 255 for c in self.cells):
            raise ValueError('地图存在无效占据概率')

    def metadata(self):
        return dict(width=self.width, height=self.height, resolution=self.resolution,
                    origin=dict(x=self.x, y=self.y, yaw=self.yaw))

    def content_id(self):
        return hashlib.sha256(json.dumps(self.metadata(), sort_keys=True).encode() + self.cells).hexdigest()

    def pixels(self, preview=False):
        # ROS row zero is the bottom row; image row zero is the top row.
        # Display intermediate probabilities while SLAM accumulates evidence;
        # the navigation export uses the YAML's trinary thresholds instead.
        # Unknown exports as 128: 205 would be read as free with free_thresh=0.25.
        table = (bytes(round(254*(100-i)/100) if i <= 100 else 205 for i in range(256)) if preview
                 else bytes(254 if 0 <= i <= 25 else 0 if 65 <= i <= 100 else 128 for i in range(256)))
        gray = self.cells.translate(table)
        return b''.join(gray[y*self.width:(y+1)*self.width] for y in range(self.height-1, -1, -1))

    def preview(self, revision):
        self.validate()
        pixels = self.pixels(preview=True)
        def chunk(kind, data):
            return struct.pack('!I', len(data)) + kind + data + struct.pack('!I', zlib.crc32(kind+data))
        rows = b''.join(b'\0'+pixels[y*self.width:(y+1)*self.width] for y in range(self.height))
        png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('!IIBBBBB', self.width, self.height, 8, 0, 0, 0, 0))
               + chunk(b'IDAT', zlib.compress(rows, 3)) + chunk(b'IEND', b''))
        return dict(**self.metadata(), revision=revision, contentId=self.content_id(),
                    image='data:image/png;base64,'+base64.b64encode(png).decode())


def save_snapshot(root, name, snapshot):
    if not isinstance(name, str) or not re.fullmatch(r'[\w-][\w -]{0,63}', name) or name != name.strip():
        raise ValueError('地图名称须为 1～64 个中文、字母、数字、空格、下划线或短横线，首尾不能有空格')
    snapshot.validate()
    root = Path(root).expanduser()
    root.mkdir(parents=True, exist_ok=True)
    directory = root / name
    try:
        directory.mkdir()  # Exclusive reservation: never overwrite even an empty directory.
    except FileExistsError as exc:
        raise ValueError('同名地图已存在，请使用新名称') from exc
    try:
        image = directory / 'map.pgm'
        image.write_bytes(f'P5\n# fanmao SLAM map\n{snapshot.width} {snapshot.height}\n255\n'.encode() + snapshot.pixels())
        yaml_text = (f'image: map.pgm\nmode: trinary\nresolution: {snapshot.resolution!r}\n'
                     f'origin: [{snapshot.x!r}, {snapshot.y!r}, {snapshot.yaw!r}]\n'
                     'negate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.25\n')
        # YAML is the completion marker; readers cannot see a map before its image is ready.
        temporary = directory / '.map.yaml.tmp'
        temporary.write_text(yaml_text, encoding='utf-8')
        temporary.replace(directory / 'map.yaml')
        return dict(name=name, path=str(directory / 'map.yaml'), savedAt=time.strftime('%Y-%m-%d %H:%M:%S'),
                    contentId=snapshot.content_id())
    except Exception:
        shutil.rmtree(directory)  # Only the new directory reserved by this call.
        raise

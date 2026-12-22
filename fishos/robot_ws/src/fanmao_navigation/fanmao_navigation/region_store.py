"""Offline saved-map editing. Never initializes ROS or publishes robot commands."""
from array import array
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import sys
import tempfile
from types import SimpleNamespace as NS

from PIL import Image
import yaml

from fanmao_navigation.map_store import MAX_CELLS, Snapshot

from fanmao_navigation.geometry import contains, validate_polygon
from fanmao_navigation.map_geometry import check_target, map_signature, map_xy

MAX_DOCUMENT = 2_000_000


def read_bytes(path, limit=MAX_DOCUMENT):
    if path.stat().st_size > limit:
        raise ValueError(f'文件超过大小限制：{path.name}')
    return path.read_bytes()


def finite(value):
    return type(value) in (float, int) and math.isfinite(value)


def load_map(path):
    path = Path(path).expanduser().resolve(strict=True)
    raw = read_bytes(path)
    config = yaml.safe_load(raw)
    if not isinstance(config, dict) or config.get('mode', 'trinary') != 'trinary':
        raise ValueError('目前支持 trinary 模式的地图 YAML')
    origin, resolution = config.get('origin'), config.get('resolution')
    free, occupied = config.get('free_thresh'), config.get('occupied_thresh')
    if (not isinstance(origin, list) or len(origin) != 3 or not all(finite(v) for v in origin)
            or not finite(resolution) or resolution <= 0 or not finite(free) or not finite(occupied)
            or not 0 <= free < occupied <= 1 or config.get('negate') not in (0, 1)
            or not isinstance(config.get('image'), str)):
        raise ValueError('地图分辨率、原点、阈值或图像配置无效')
    image_path = (path.parent / config['image']).resolve(strict=True)
    image_bytes = read_bytes(image_path, 32_000_000)
    from io import BytesIO
    with Image.open(BytesIO(image_bytes)) as image:
        if image.format not in ('PPM', 'PNG') or image.mode != 'L':
            raise ValueError('目前支持无透明通道的 8 位灰度 PGM / PNG 地图')
        width, height = image.size
        if not 0 < width*height <= MAX_CELLS:
            raise ValueError('地图不能超过 400 万栅格')
        # Same trinary comparison and bottom-up ordering as Nav2 Humble map_io.
        table = []
        for shade in range(256):
            probability = shade/255 if config['negate'] else 1-shade/255
            table.append(100 if occupied < probability else 0 if probability < free else 255)
        raw_pixels = image.tobytes()
        pixels = raw_pixels.translate(bytes(table))
        cells = b''.join(pixels[row*width:(row+1)*width] for row in range(height-1, -1, -1))
        legacy = (b'# fanmao SLAM map' in image_bytes[:100] and table[205] == 0 and 205 in raw_pixels)
        if legacy:
            table[205] = 255
            conservative = raw_pixels.translate(bytes(table))
            conservative = b''.join(conservative[row*width:(row+1)*width] for row in range(height-1, -1, -1))
    # OccupancyGrid.resolution is float32; use its exact representation in the
    # existing navigation fingerprint, while origin and quaternion are float64.
    resolution = struct.unpack('f', struct.pack('f', resolution))[0]
    x, y, yaw = map(float, origin)
    grid = NS(header=NS(frame_id='map'), info=NS(width=width, height=height, resolution=resolution,
              origin=NS(position=NS(x=x, y=y, z=0.0),
                        orientation=NS(x=0.0, y=0.0, z=math.sin(yaw/2), w=math.cos(yaw/2)))),
              data=array('b', cells))
    if legacy:
        grid.check_data = array('b', conservative)
    snapshot = Snapshot(width, height, resolution, x, y, yaw, conservative if legacy else cells)
    snapshot.validate()
    revision = hashlib.sha256(raw+b'\0'+image_bytes).hexdigest()
    return path, grid, snapshot, revision


def database_path(path):
    # Keep the established map.yaml + regions.json layout. Flat legacy maps
    # receive their own sidecar so siblings never share unrelated regions.
    return path.with_name('regions.json' if path.stem == 'map' else path.stem+'.regions.json')


def validate_regions(regions, grid):
    if not isinstance(regions, list) or len(regions) > 200:
        raise ValueError('区域列表无效，最多支持 200 个区域')
    result = {}
    for region in regions:
        if not isinstance(region, dict):
            raise ValueError('区域数据无效')
        name, points, target = region.get('name'), region.get('polygon'), region.get('target')
        kind = region.get('kind', 'work')
        speed_percent = region.get('speedPercent', 50)
        if kind not in ('work', 'keepout', 'speed'):
            raise ValueError(f'{name or "区域"}：区域类型无效')
        if kind == 'speed' and (type(speed_percent) is not int or not 1 <= speed_percent <= 100):
            raise ValueError(f'{name or "区域"}：限速须为 1～100%')
        if kind != 'work' and target is not None:
            raise ValueError(f'{name}：禁行区或限速区不能设置停车点')
        if (not isinstance(name, str) or not 1 <= len(name) <= 64 or name != name.strip()
                or any(ord(c) < 32 for c in name)):
            raise ValueError('区域名称须为 1～64 个字符，首尾不能有空格或控制字符')
        if name in result:
            raise ValueError(f'区域名称重复：{name}')
        if not isinstance(points, list) or any(not isinstance(p, list) or len(p) != 2
                                               or not all(finite(v) for v in p) for p in points):
            raise ValueError(f'{name}：区域顶点无效')
        try:
            validate_polygon(points)
            for x, y in points:
                mx, my = map_xy(grid, x, y)
                if not (0 <= mx <= grid.info.width*grid.info.resolution and
                        0 <= my <= grid.info.height*grid.info.resolution):
                    raise ValueError('区域顶点不能位于地图外')
            if target is not None:
                if not isinstance(target, dict) or not all(finite(target.get(k)) for k in ('x', 'y', 'yaw')):
                    raise ValueError('停车点坐标或朝向无效')
                if not contains(points, target['x'], target['y']):
                    raise ValueError('停车点必须位于所属区域内')
                check_target(grid, target['x'], target['y'])
                target = {k: target[k] for k in ('x', 'y', 'yaw')}
            result[name] = dict(polygon=points, target=target, kind=kind,
                                **({'speedPercent': speed_percent} if kind == 'speed' else {}))
        except ValueError as exc:
            raise ValueError(f'{name}：{exc}') from exc
    return result


def read_database(path, signature):
    if not path.exists():
        return [], 'missing'
    raw = read_bytes(path)
    data = json.loads(raw)
    if not isinstance(data, dict) or data.get('version') != 1 or data.get('frame_id') != 'map' or not isinstance(data.get('regions'), dict):
        raise ValueError('已有区域文件格式无效，未覆盖；请检查原文件')
    if data.get('map_sha256') != signature:
        raise ValueError('区域文件与地图指纹不匹配，未覆盖；请核对地图或使用新的地图目录')
    regions = []
    for name, region in data['regions'].items():
        if not isinstance(region, dict) or not isinstance(region.get('polygon'), list):
            raise ValueError('已有区域边界格式无效，未覆盖')
        points, target = region['polygon'], region.get('target')
        if (len(points) > 100 or any(not isinstance(p, list) or len(p) != 2
                                   or not all(finite(v) for v in p) for p in points)
                or (target is not None and (not isinstance(target, dict)
                    or not all(finite(target.get(k)) for k in ('x', 'y', 'yaw'))))):
            raise ValueError('已有区域坐标无效，未覆盖')
        kind = region.get('kind', 'work')
        speed_percent = region.get('speedPercent', 50)
        regions.append(dict(id=name, name=name, polygon=points, target=target,
                            kind=kind, **({'speedPercent': speed_percent} if kind == 'speed' else {})))
    if len(regions) > 200:
        raise ValueError('区域文件超过 200 个区域限制')
    return regions, hashlib.sha256(raw).hexdigest()


def load_document(path):
    path, grid, snapshot, revision = load_map(path)
    signature = map_signature(grid)
    file = database_path(path)
    regions, database_revision = read_database(file, signature)
    # Old targets may fail current clearance checks. Let users repair them, but
    # require every target to pass again before the document can be saved.
    issues = (['旧版客户端地图的阈值会将未知格读为空闲；本页按未知格检查停车点。导航前请重新建图导出或修正地图阈值，并重新核对区域。']
              if hasattr(grid, 'check_data') else [])
    for region in regions:
        try:
            validate_regions([region], grid)
        except (ValueError, TypeError) as exc:
            issues.append(str(exc))
    return dict(path=str(path), regionsPath=str(file), mapRevision=revision,
                revision=database_revision, mapSignature=signature, frame=snapshot.preview(0),
                regions=regions, issues=issues)


def save_document(request):
    path, grid, _, revision = load_map(request['path'])
    if revision != request.get('mapRevision'):
        raise ValueError('地图文件已被修改，请重新加载后编辑；本次未保存')
    signature = map_signature(grid)
    file = database_path(path)
    if file.is_symlink():
        raise ValueError('区域文件不能是符号链接')
    with Path(str(file)+'.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        _, current = read_database(file, signature)
        if current != request.get('revision'):
            raise ValueError('区域文件已被其他程序修改，请重新加载后编辑；本次未覆盖')
        regions = validate_regions(request.get('regions'), grid)
        data = dict(version=1, frame_id='map', map_sha256=signature, regions=regions)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False, encoding='utf-8') as output:
                temporary = Path(output.name)
                json.dump(data, output, ensure_ascii=False, indent=2, allow_nan=False)
                output.write('\n')
                output.flush()
                os.fsync(output.fileno())
            if load_map(path)[3] != revision:
                raise ValueError('地图在保存期间发生变化，请重新加载；本次未保存')
            os.replace(temporary, file)
        finally:
            if temporary: temporary.unlink(missing_ok=True)
    return load_document(path)


def list_maps(directory):
    root = Path(directory).expanduser()
    if not root.exists(): return []
    paths = [*root.glob('*.yaml'), *root.glob('*.yml'), *root.glob('*/*.yaml'), *root.glob('*/*.yml')]
    return [dict(path=str(path.resolve()), name=str(path.relative_to(root)), modified=path.stat().st_mtime)
            for path in sorted(paths, key=lambda p: p.stat().st_mtime, reverse=True)[:500]
            if path.is_file()]


def main():
    try:
        request = json.loads(sys.stdin.read(MAX_DOCUMENT+1))
        method = request['method']
        if method == 'list': result = list_maps(request['directory'])
        elif method == 'load': result = load_document(request['path'])
        elif method == 'save': result = save_document(request)
        else: raise ValueError('未知区域操作')
        print(json.dumps(dict(result=result), ensure_ascii=False, allow_nan=False))
    except Exception as exc:
        print(json.dumps(dict(error=str(exc)), ensure_ascii=False))
        sys.exit(1)


if __name__ == '__main__':
    main()

"""统一读取地图文件，管理页保留 issue，导航页使用同一份已验证资产。"""
import json
import math

import yaml
from PIL import Image


def read_metadata(folder):
    if folder is None or not (folder / 'meta.json').is_file():
        return {}
    path = folder / 'meta.json'
    if path.is_symlink():
        raise ValueError('meta.json must be a regular file')
    value = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(value, dict):
        raise ValueError('meta.json is not an object')
    for key in ('preset', 'created'):
        if value.get(key) is not None and not isinstance(value[key], str):
            raise ValueError(f'Invalid map metadata: {key}')
    return value


def read_grid(path, root):
    if not path.resolve().is_relative_to(root):
        raise ValueError('Map YAML must be inside the map library')
    try:
        info = yaml.safe_load(path.read_text(encoding='utf-8'))
        if not isinstance(info, dict) or not isinstance(info.get('image'), str):
            raise ValueError('Invalid map YAML or image field')
        image = (path.parent / info['image']).resolve()
        if not image.is_relative_to(root) or not image.is_file():
            raise ValueError(f"image {info['image']} not found")
        resolution = float(info['resolution'])
        if not isinstance(info['origin'], list) or len(info['origin']) != 3:
            raise ValueError('Invalid origin')
        origin = [float(v) for v in info['origin']]
        if resolution <= 0 or not all(math.isfinite(v) for v in (resolution, *origin)):
            raise ValueError('Invalid resolution or origin')
        with Image.open(image) as im:
            w, h = im.size
        if not all(math.isfinite(n * resolution) for n in (w, h)):
            raise ValueError('Invalid grid size')
    except (KeyError, TypeError, OverflowError, yaml.YAMLError, Image.DecompressionBombError) as exc:
        raise ValueError(f'Invalid grid: {exc}') from exc
    return {'resolution': resolution, 'width': w, 'height': h, 'origin': origin}, image


def preview_cloud(folder, root):
    if folder:
        for filename in ('map_voxel.pcd', 'map.pcd'):
            path = folder / filename
            if path.is_file() and path.resolve().is_relative_to(root):
                return path
    return None

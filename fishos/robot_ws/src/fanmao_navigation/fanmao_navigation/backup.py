"""Portable maps/regions/routes ZIPs. Offline, bounded, never overwrite maps."""
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import tempfile
import uuid
import zipfile

import yaml

from .region_store import database_path, load_document, read_bytes

MAX_JSON = 2_000_000
MAX_TOTAL = 512_000_000
MAX_ARCHIVE = 256_000_000
MAX_MAPS = 100


def dumps(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False).encode('utf-8')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def text(value, limit=128):
    return isinstance(value, str) and 0 < len(value) <= limit and not any(ord(c) < 32 for c in value)


def number(value, low, high, integer=False):
    return (type(value) in ((int,) if integer else (float, int))
            and math.isfinite(value) and low <= value <= high)


def route_shape(route):
    if (not isinstance(route, dict) or not text(route.get('id')) or not text(route.get('name'), 48)
            or not isinstance(route.get('mapPath'), str)
            or not all(isinstance(route.get(k), str) for k in ('mapRevision', 'revision'))
            or not number(route.get('repeat'), 1, 100, True)
            or not number(route.get('timeout'), 10, 1800)
            or not number(route.get('totalTimeout'), 10, 86400)
            or not isinstance(route.get('waypoints'), list) or not 2 <= len(route['waypoints']) <= 20):
        raise ValueError('路线模板格式或站点数量无效，请在任务中心核对后重新保存')
    for stop in route['waypoints']:
        if (not isinstance(stop, dict) or not text(stop.get('regionId'), 128)
                or not text(stop.get('name'), 64) or not number(stop.get('dwell'), 0, 300)
                or ('capture' in stop and type(stop['capture']) is not bool)
                or ('yaw' in stop and not number(stop['yaw'], -math.pi, math.pi))):
            raise ValueError('路线站点配置无效，请重新保存路线')
    # Carry only the public route fields, never browser/profile metadata.
    result = {k: route[k] for k in ('id', 'name', 'mapPath', 'mapRevision', 'revision',
                                  'repeat', 'timeout', 'totalTimeout')}
    result['waypoints'] = [{k: stop[k] for k in ('regionId', 'name', 'dwell', 'capture', 'yaw') if k in stop}
                           for stop in route['waypoints']]
    return result


def checked_document(path):
    document = load_document(path)
    if document['issues']:
        raise ValueError(f'{Path(path).name}：请先修复区域或地图问题：{document["issues"][0]}')
    document.pop('frame', None)
    return document


def needs_review(route, document):
    targets = {r['id'] for r in document['regions']
               if r['target'] is not None and r['kind'] == 'work'}
    return (route['mapRevision'] != document['mapRevision']
            or route['revision'] != document['revision']
            or any(stop['regionId'] not in targets for stop in route['waypoints']))


def summary(manifest):
    return dict(createdAt=manifest['createdAt'], routeCount=len(manifest['routes']),
                warnings=[f'路线“{r["name"]}”需要重新核对地图和停车点'
                          for r in manifest['routes'] if r['needsReview']],
                maps=[dict(name=m['name'], regions=m['regions'],
                           routes=sum(r['mapId'] == m['id'] for r in manifest['routes']))
                      for m in manifest['maps']])


def export_backup(paths, routes, destination):
    if not isinstance(paths, list) or not 1 <= len(paths) <= MAX_MAPS or len(set(paths)) != len(paths):
        raise ValueError('请选择 1～100 张不同地图')
    if not isinstance(routes, list) or len(routes) > 500 or len(dumps(routes)) > MAX_JSON:
        raise ValueError('路线数据过多或格式无效')
    destination = Path(destination).expanduser().absolute()
    if destination.suffix.lower() != '.zip':
        raise ValueError('备份文件必须使用 .zip 扩展名')
    manifest = dict(format='fanmao-map-routes', version=1,
                    createdAt=datetime.now(timezone.utc).isoformat(), maps=[], routes=[], files={})
    payloads = {}
    documents = {}
    for index, path in enumerate(paths):
        doc = checked_document(path)
        path = Path(doc['path'])
        if str(path) in documents:
            raise ValueError('不能重复选择同一张地图')
        original = read_bytes(path)
        config = yaml.safe_load(original)
        image = (path.parent/config['image']).resolve(strict=True)
        image_raw = read_bytes(image, 32_000_000)
        # Source files are captured as one coherent revision, not from a changing map.
        if sha(original+b'\0'+image_raw) != doc['mapRevision']:
            raise ValueError('地图在备份期间发生变化，请重试')
        map_id = str(index)
        image_name = 'image.png' if image_raw.startswith(b'\x89PNG') else 'image.pgm'
        base = f'maps/{map_id}/'
        config['image'] = image_name
        payloads[base+'map.yaml'] = yaml.safe_dump(config, allow_unicode=True).encode()
        payloads[base+image_name] = image_raw
        regions_file = database_path(path)
        if regions_file.exists():
            region_raw = read_bytes(regions_file)
            if sha(region_raw) != doc['revision']:
                raise ValueError('区域在备份期间发生变化，请重试')
            payloads[base+'regions.json'] = region_raw
        elif doc['revision'] != 'missing':
            raise ValueError('区域在备份期间被删除，请重试')
        if sum(map(len, payloads.values())) > MAX_TOTAL:
            raise ValueError('备份内容超过 512 MB，请分批备份')
        manifest['maps'].append(dict(id=map_id, name=path.parent.name if path.stem == 'map' else path.stem,
                                     image=image_name, regions=len(doc['regions']),
                                     sourceMapRevision=doc['mapRevision'], sourceRevision=doc['revision']))
        documents[str(path)] = (map_id, doc)
    for value in routes:
        # Routes for unselected maps remain local. Unbound legacy templates must be migrated first.
        if not isinstance(value, dict):
            raise ValueError('本机路线数据无效，未生成备份')
        candidate = value.get('mapPath')
        if not isinstance(candidate, str):
            raise ValueError('本机路线数据无效，未生成备份')
        if not candidate or str(Path(candidate).expanduser().resolve()) not in documents:
            continue
        route = route_shape(value)
        map_id, doc = documents[str(Path(candidate).expanduser().resolve())]
        route['mapPath'] = ''
        route.update(mapId=map_id, needsReview=needs_review(value, doc))
        manifest['routes'].append(route)
    if len({r['id'] for r in manifest['routes']}) != len(manifest['routes']):
        raise ValueError('路线标识重复，请核对本机路线')
    if sum(map(len, payloads.values())) > MAX_TOTAL:
        raise ValueError('备份内容超过 512 MB，请分批备份')
    # Never let a chosen destination replace one of the source assets.
    protected = {Path(p).resolve() for p in paths}
    for path in protected.copy():
        protected.add(database_path(path).resolve())
        protected.add((path.parent/yaml.safe_load(read_bytes(path))['image']).resolve())
    if destination.resolve() in protected:
        raise ValueError('备份目标不能覆盖地图或区域文件')
    manifest['files'] = {name: sha(raw) for name, raw in payloads.items()}
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as temporary:
        temporary_path = Path(temporary.name)
    try:
        with zipfile.ZipFile(temporary_path, 'w', zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('manifest.json', dumps(manifest))
            for name, raw in payloads.items(): archive.writestr(name, raw)
        if temporary_path.stat().st_size > MAX_ARCHIVE:
            raise ValueError('压缩备份超过 256 MB，请分批备份')
        with temporary_path.open('rb') as stream: os.fsync(stream.fileno())
        os.replace(temporary_path, destination)
    finally:
        temporary_path.unlink(missing_ok=True)
    return dict(path=str(destination), **summary(manifest))


def read_archive(path, stage):
    raw = read_bytes(Path(path), MAX_ARCHIVE)
    from io import BytesIO
    with zipfile.ZipFile(BytesIO(raw)) as archive:
        entries = archive.infolist()
        names = [e.filename for e in entries]
        if len(entries) > 401 or len(set(names)) != len(names) or 'manifest.json' not in names:
            raise ValueError('备份目录重复、缺少清单或文件数量过多')
        if sum(e.file_size for e in entries) > MAX_TOTAL:
            raise ValueError('备份解压大小超过 512 MB')
        for entry in entries:
            parts = PurePosixPath(entry.filename)
            if (parts.is_absolute() or '..' in parts.parts or '\\' in entry.filename
                    or str(parts) != entry.filename or entry.is_dir()
                    or stat.S_ISLNK(entry.external_attr >> 16) or entry.flag_bits & 1):
                raise ValueError('备份含不安全的路径、链接或加密文件')
            limit = 32_000_000 if entry.filename.endswith(('.pgm', '.png')) else MAX_JSON
            if entry.file_size > limit: raise ValueError('备份内文件超过大小限制')
        manifest = json.loads(archive.read('manifest.json'))
        if (not isinstance(manifest, dict) or manifest.get('format') != 'fanmao-map-routes'
                or type(manifest.get('version')) is not int or manifest['version'] != 1
                or not text(manifest.get('createdAt')) or not isinstance(manifest.get('maps'), list)
                or not 1 <= len(manifest['maps']) <= MAX_MAPS
                or not isinstance(manifest.get('routes'), list) or len(manifest['routes']) > 500
                or not isinstance(manifest.get('files'), dict)):
            raise ValueError('不支持的备份格式或版本')
        expected = {'manifest.json'}
        documents = {}
        for index, item in enumerate(manifest['maps']):
            if (not isinstance(item, dict) or item.get('id') != str(index) or not text(item.get('name'), 255)
                    or item.get('image') not in ('image.pgm', 'image.png')
                    or not all(isinstance(item.get(k), str) for k in ('sourceMapRevision', 'sourceRevision'))):
                raise ValueError('备份地图清单无效')
            base = f'maps/{index}/'
            required = [base+'map.yaml', base+item['image']]
            if base+'regions.json' in names: required.append(base+'regions.json')
            config = yaml.safe_load(archive.read(base+'map.yaml'))
            if not isinstance(config, dict) or config.get('image') != item['image']:
                raise ValueError('地图图像引用必须指向备份内对应的图像')
            for name in required:
                value = archive.read(name)
                if manifest['files'].get(name) != sha(value):
                    raise ValueError('备份校验失败，文件损坏或被修改')
                output = stage/name
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_bytes(value)
                expected.add(name)
            doc = checked_document(stage/base/'map.yaml')
            if item.get('regions') != len(doc['regions']): raise ValueError('区域数量与清单不一致')
            # The YAML filename changes in the bundle; semantic map signature remains unchanged.
            if item['sourceRevision'] != doc['revision']:
                raise ValueError('区域版本与清单不一致')
            documents[str(index)] = doc
        if set(names) != expected or set(manifest['files']) != expected-{'manifest.json'}:
            raise ValueError('备份包含未声明文件或缺失文件')
        ids = set()
        for route in manifest['routes']:
            route_shape(route)
            if (route.get('mapId') not in documents or type(route.get('needsReview')) is not bool
                    or route['id'] in ids):
                raise ValueError('路线地图关联或标识无效')
            ids.add(route['id'])
            item = manifest['maps'][int(route['mapId'])]
            original_doc = dict(documents[route['mapId']], mapRevision=item['sourceMapRevision'])
            if not route['needsReview'] and needs_review(route, original_doc):
                raise ValueError('路线与地图、区域版本或停车点不一致')
    return manifest, sha(raw)


def preview_backup(path):
    with tempfile.TemporaryDirectory(prefix='fanmao-backup-check-') as directory:
        manifest, digest = read_archive(path, Path(directory))
    return dict(digest=digest, **summary(manifest))


def restore_backup(path, digest, directory):
    root = Path(directory).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    destination = root/('restored-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8])
    with tempfile.TemporaryDirectory(prefix='.fanmao-restore-', dir=root) as temporary:
        stage = Path(temporary)
        unpack = stage/'unpack'
        manifest, actual = read_archive(path, unpack)
        if actual != digest:
            raise ValueError('备份文件在预览后发生变化，请重新选择')
        output = stage/'ready'
        output.mkdir()
        docs = {}
        paths = []
        for item in manifest['maps']:
            index = item['id']
            source = unpack/'maps'/index
            # A flat layout inside one new directory remains discoverable by list_maps.
            name = ''.join(c if c.isalnum() or c in '-_' else '-' for c in item['name'])[:60]
            stem = f'{int(index)+1:02d}-'+(name or 'map')
            config = yaml.safe_load((source/'map.yaml').read_bytes())
            image_name = stem+Path(item['image']).suffix
            config['image'] = image_name
            target = output/(stem+'.yaml')
            target.write_text(yaml.safe_dump(config, allow_unicode=True), encoding='utf-8')
            shutil.copyfile(source/item['image'], output/image_name)
            if (source/'regions.json').exists():
                shutil.copyfile(source/'regions.json', database_path(target))
            doc = checked_document(target)
            docs[index] = doc
            paths.append(str(destination/target.name))
        routes = []
        for route in manifest['routes']:
            restored = route_shape(route)
            doc = docs[route['mapId']]
            restored.update(id=str(uuid.uuid4()), mapPath=paths[int(route['mapId'])],
                            mapRevision='' if route['needsReview'] else doc['mapRevision'],
                            revision='' if route['needsReview'] else doc['revision'])
            routes.append(restored)
        # Retain portable route data even if browser storage is full after restoration.
        (output/'restored-routes.json').write_bytes(dumps(routes))
        (output/'backup-info.json').write_bytes(dumps(summary(manifest)))
        # Publishing the complete directory is atomic; existing maps are never touched.
        os.rename(output, destination)
    return dict(directory=str(destination), maps=paths, routes=routes, warnings=summary(manifest)['warnings'])


def main():
    try:
        request = json.loads(sys.stdin.read(MAX_JSON+1))
        method = request['method']
        if method == 'export':
            result = export_backup(request['paths'], request['routes'], request['destination'])
        elif method == 'preview': result = preview_backup(request['path'])
        elif method == 'restore': result = restore_backup(request['path'], request['digest'], request['directory'])
        else: raise ValueError('未知备份操作')
        print(dumps(dict(result=result)).decode())
    except Exception as exc:
        print(dumps(dict(error=str(exc))).decode())
        sys.exit(1)


if __name__ == '__main__': main()

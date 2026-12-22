"""Offline, read-only diagnostic and inspection ZIP exports. No ROS dependency."""
import csv
import hashlib
import html
import io
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from zipfile import ZipFile, ZIP_DEFLATED

from PIL import Image
from fanmao_inspection.upload import load_config

TERMINAL = {'succeeded', 'failed', 'cancelled', 'timed_out', 'interrupted'}
LABELS = {'succeeded': '已到达', 'failed': '失败', 'cancelled': '已取消',
          'timed_out': '超时', 'interrupted': '已中断', 'skipped': '已跳过',
          'uploaded': '已上传', 'pending': '待上传', 'local_only': '上传未配置（仅本地保存）'}
SECRET = re.compile(r'password|passwd|secret|token|authorization|credential|api.?key', re.I)
TASK_KEYS = {'id', 'name', 'mapPath', 'mapRevision', 'status', 'target', 'timeout',
             'startedAt', 'endedAt', 'distance', 'elapsed', 'recoveries', 'message',
             'routeId', 'routeName', 'routeRepeat', 'routeCycle', 'routeLength',
             'stations', 'stationResults', 'pausedSeconds', 'totalTimeout'}
STATE_KEYS = {'bridge', 'connected', 'battery', 'config', 'odom', 'scan', 'pose',
              'nearest', 'scanFilter', 'armed', 'canArm', 'blockReason', 'stopReason',
              'command', 'services', 'limits', 'logs', 'mapping', 'navigation', 'incidentError'}
MAX_JSON = 64 * 1024 * 1024
MAX_BUNDLE = 256 * 1024 * 1024


def scrub(value):
    if isinstance(value, dict):
        return {k: '[已脱敏]' if SECRET.search(k) else scrub(v) for k, v in value.items()}
    if isinstance(value, list):
        return [scrub(v) for v in value]
    if isinstance(value, str):
        value = re.sub(r'(https?://)[^/\s@]+@', r'\1[已脱敏]@', value, flags=re.I)
        value = re.sub(r'(https?://[^\s?]+)\?[^\s]*', r'\1?[已脱敏]', value, flags=re.I)
        value = re.sub(r'(?i)((?:bearer|basic)\s+)\S+', r'\1[已脱敏]', value)
        return re.sub(r'(?i)((?:password|passwd|token|secret|api[_-]?key|authorization)\s*[:=]\s*)(?:"[^"]*"|\'[^\']*\'|[^\s,;]+)', r'\1[已脱敏]', value)
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def read_list(path, limit):
    if path.stat().st_size > MAX_JSON:
        raise ValueError('记录文件过大')
    with path.open('rb') as source:
        raw = source.read(MAX_JSON + 1)
    if len(raw) > MAX_JSON:
        raise ValueError('记录文件过大')
    data = json.loads(raw)
    if not isinstance(data, list) or len(data) > limit or any(not isinstance(v, dict) for v in data):
        raise ValueError('记录文件格式无效')
    return data


def stamp(value):
    if not isinstance(value, (int, float)) or not math.isfinite(value):
        return '—'
    try:
        return datetime.fromtimestamp(value / 1000, ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M:%S')
    except (ValueError, OSError, OverflowError):
        return '—'


def encoded(data):
    return json.dumps(scrub(data), ensure_ascii=False, indent=2, allow_nan=False).encode()


def diagnostic(payload, warnings):
    state = {k: v for k, v in payload.get('state', {}).items() if k in STATE_KEYS}
    # Omit full history and high-volume live geometry; historical fault snapshots retain geometry.
    if isinstance(state.get('navigation'), dict):
        state['navigation'] = {k: v for k, v in state['navigation'].items() if k not in {'history', 'scanPoints', 'path'}}
    path = Path(os.environ.get('FANMAO_INCIDENTS_FILE', str(Path(os.environ.get('XDG_STATE_HOME', str(Path.home()/'.local/share')))/'fanmao/incidents.json')))
    incidents = []
    try:
        if path.exists():
            incidents = read_list(path, 30)
        else:
            warnings.append('没有已保存的故障快照')
    except Exception:
        warnings.append('故障快照无法读取，原文件未修改')
    logs = state.get('logs') or []
    text = '\n'.join(f'{v.get("time", "")} {v.get("message", "")}' for v in logs if isinstance(v, dict))
    return {'state.json': encoded(state), 'incidents.json': encoded(incidents),
            'environment.json': encoded(payload.get('environment', {})),
            'camera.json': encoded(payload.get('camera', {})),
            'logs.txt': scrub(text).encode(),
            'README.txt': 'fanmao 诊断包\n快照代表导出时客户端观测状态，故障快照为历史记录。\n包含设备 IP、本地路径、运行日志；分享前请检查内容。\n不包含视频、照片、原始配置文件或环境变量。常见凭据已脱敏，但无法保证日志中所有敏感文本均可识别。\n'.encode()}


def load_task(payload):
    identity = payload.get('taskId')
    if not isinstance(identity, str) or not 1 <= len(identity) <= 128:
        raise ValueError('无效的任务标识')
    task = payload.get('task')
    if not isinstance(task, dict) or task.get('id') != identity:
        domain = payload.get('domainId', 0)
        if not isinstance(domain, int) or not 0 <= domain <= 232:
            raise ValueError('无效的 ROS Domain')
        path = Path(os.environ.get('FANMAO_TASKS_FILE', str(Path.home()/'.local/share/fanmao'/f'navigation-{domain}.json')))
        task = next((t for t in read_list(path, 50) if t.get('id') == identity), None)
    if not task or task.get('status') not in TERMINAL:
        raise ValueError('只能导出已结束的任务报告')
    task = scrub({k: v for k, v in task.items() if k in TASK_KEYS})
    if not isinstance(task.get('stationResults', []), list) or len(task.get('stationResults', [])) > 2000:
        raise ValueError('站点记录格式无效或过多')
    stations = task.get('stations', [])
    if not isinstance(stations, list) or len(stations) > 2000 or any(not isinstance(s, dict) for s in stations):
        raise ValueError('计划站点格式无效')
    return task


def read_photo(root, task_id, result):
    photo = result.get('photo')
    if not isinstance(photo, dict) or not isinstance(photo.get('id'), str):
        raise ValueError('未保存照片')
    identity = photo['id']
    if len(identity) > 192 or identity != f'{task_id}:{result.get("cycle")}:{result.get("index")}':
        raise ValueError('照片与站点不匹配')
    database = root/'photos.sqlite3'
    with sqlite3.connect(database.resolve().as_uri()+'?mode=ro', uri=True, timeout=5) as db:
        row = db.execute('SELECT path, metadata, status FROM photos WHERE id=?', (identity,)).fetchone()
    if not row:
        raise ValueError('照片记录不存在')
    path, metadata, status = Path(row[0]), json.loads(row[1]), row[2]
    expected = root/(hashlib.sha256(identity.encode()).hexdigest()+'.jpg')
    if path.is_symlink() or path.absolute() != expected.absolute() or path.resolve().parent != root.resolve():
        raise ValueError('照片路径无效')
    if metadata.get('taskId') != task_id or metadata.get('cycle') != result.get('cycle') or metadata.get('index') != result.get('index'):
        raise ValueError('照片元数据与站点不匹配')
    if path.stat().st_size > 1024 * 1024:
        raise ValueError('照片文件过大')
    with path.open('rb') as source:
        data = source.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024:
        raise ValueError('照片文件过大')
    with Image.open(io.BytesIO(data)) as img:
        if img.format != 'JPEG' or img.width * img.height > 16_000_000:
            raise ValueError('照片格式无效')
        img.verify()
    return data, metadata, status


def report(payload, warnings):
    task = load_task(payload)
    root = Path(os.environ.get('FANMAO_DATA_DIR', str(Path.home()/'.local/share/fanmao')))/'inspection'
    files, records, rows = {}, [], []
    photo_bytes = 0
    try:
        upload_configured = bool(load_config())
    except Exception:
        upload_configured = None
        warnings.append('上传配置不可用，上传状态以本地数据库记录为准')
    def esc(value):
        return html.escape(str(value if value is not None else '—'), quote=True)
    def coordinate(pose):
        if not isinstance(pose, dict):
            return '—'
        return ' / '.join(str(pose.get(k, '—')) for k in ('x', 'y', 'yaw'))
    output = io.StringIO(newline='')
    writer = csv.writer(output)
    writer.writerow(['循环', '站点序号', '站点', '结果', '耗时(秒)', '结束时间(北京时间)', '说明', '照片', '拍摄时间', '上传状态'])
    for number, result in enumerate(task.get('stationResults', []), 1):
        if not isinstance(result, dict):
            raise ValueError('站点记录格式无效')
        record = {k: result.get(k) for k in ('cycle', 'index', 'name', 'outcome', 'elapsed', 'endedAt', 'message')}
        image_path, captured, upload, capture_pose = '', None, '—', None
        photo_note = '未保存照片'
        if result.get('photo'):
            try:
                data, metadata, upload = read_photo(root, task['id'], result)
                captured, capture_pose = metadata.get('capturedAt'), metadata.get('robotPose')
                if upload == 'pending' and upload_configured is False:
                    upload = 'local_only'
                photo_bytes += len(data)
                if photo_bytes > MAX_BUNDLE - 8 * 1024 * 1024:
                    raise OverflowError('照片总大小超过导出限制')
                image_path = f'photos/station-{number:04d}.jpg'
                files[image_path] = data
                photo_note = '已保存'
            except OverflowError:
                raise ValueError('照片总大小超过导出限制，请减少巡检照片')
            except Exception as exc:
                photo_note = str(exc) if isinstance(exc, ValueError) else '照片无法读取'
                warnings.append(f'站点 {number}：{photo_note}')
        record.update(photo=image_path or None, photoMessage=photo_note, capturedAt=captured, robotPose=capture_pose, uploadStatus=upload)
        records.append(record)
        values = [record['cycle'], record['index'], record['name'], LABELS.get(record['outcome'], record['outcome']), record['elapsed'], stamp(record['endedAt']), record['message'], image_path or photo_note, stamp(captured), LABELS.get(upload, upload)]
        # Prevent spreadsheet formula execution when opening user-supplied names/messages.
        writer.writerow(["'"+str(v) if str(v).lstrip().startswith(('=', '+', '-', '@', '\t', '\r')) else '' if v is None else str(v) for v in values])
        photo_html = f'<a href="{image_path}"><img src="{image_path}" alt="站点 {number} 照片"></a>' if image_path else esc(photo_note)
        rows.append('<tr>'+''.join(f'<td>{esc(v)}</td>' for v in values[:7])+f'<td>{photo_html}<p>{esc(stamp(captured))} · {esc(LABELS.get(upload, upload))}</p><p>拍照位置（m / rad）：{esc(coordinate(capture_pose))}</p></td></tr>')
    planned = task.get('stations') or []
    planned_table = '<table><thead><tr><th>序号</th><th>站点</th><th>目标 X / Y / 朝向（m / rad）</th><th>停留（s）</th><th>拍照</th></tr></thead><tbody>' + ''.join(
        '<tr>'+''.join(f'<td>{esc(v)}</td>' for v in (i, station.get('name'), coordinate(station.get('target')), station.get('dwell', 0), '是' if station.get('capture') else '否'))+'</tr>'
        for i, station in enumerate(planned, 1)) + '</tbody></table>'
    report_data = {'task': task, 'records': records, 'warnings': warnings,
                   'summary': {'stationExecutions': len(records), 'photos': len(files),
                               'outcomes': {k: sum(r['outcome'] == k for r in records) for k in ('succeeded', 'failed', 'skipped')}},
                   'note': '记录仅表示导航及拍照执行结果，不代表识别了设备故障或现场安全状况。未出现站点记录的计划站点不视为已巡检。'}
    document = f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>巡检报告 · {esc(task.get('name'))}</title>
<style>body{{font:14px system-ui,sans-serif;color:#172331;max-width:1200px;margin:32px auto;padding:0 20px}}h1{{font-size:24px}}table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ccd5df;padding:8px;text-align:left;vertical-align:top}}img{{max-width:260px;width:100%}}p{{white-space:pre-wrap;overflow-wrap:anywhere}}@media print{{body{{margin:0}}button{{display:none}}tr{{break-inside:avoid}}}}</style>
<h1>fanmao 巡检报告</h1><button onclick="window.print()">打印 / 保存为 PDF</button>
<p>任务：{esc(task.get('name'))} · ID：{esc(task['id'])}\n结果：{esc(LABELS.get(task['status'], task['status']))}\n地图：{esc(task.get('mapPath'))}\n开始：{stamp(task.get('startedAt'))} · 结束：{stamp(task.get('endedAt'))}（北京时间）\n耗时：{esc(task.get('elapsed'))} 秒 · 剩余距离：{esc(task.get('distance'))} m · 恢复次数：{esc(task.get('recoveries'))}\n说明：{esc(task.get('message'))}\n计划站点：{len(planned)} · 计划循环：{esc(task.get('routeRepeat', 1))} · 已记录站点执行：{len(records)} · 照片：{len(files)}</p>
<p>目标坐标（地图坐标，m / rad）：{esc(coordinate(task.get('target')))}</p>
<h2>计划站点</h2>{planned_table if planned else '<p>单点导航任务，无巡检站点计划</p>'}
<h2>站点执行记录</h2><table><thead><tr>{''.join('<th>'+esc(v)+'</th>' for v in ['循环','序号','站点','结果','耗时(s)','结束时间','说明','照片'])}</tr></thead><tbody>{''.join(rows)}</tbody></table>
<p>站点执行统计：到达 {report_data['summary']['outcomes']['succeeded']} · 失败 {report_data['summary']['outcomes']['failed']} · 跳过 {report_data['summary']['outcomes']['skipped']}</p><p>{esc(report_data['note'])}</p><p>导出提示：{esc('；'.join(warnings) or '无')}\n解压整个 ZIP 后打开 report.html；照片使用相对路径。</p></html>'''
    files.update({'report.html': document.encode(), 'report.json': encoded(report_data), 'stations.csv': ('\ufeff'+output.getvalue()).encode()})
    return files


def export(payload):
    warnings = []
    kind = payload.get('method')
    if kind not in {'diagnostic', 'report'}:
        raise ValueError('无效的导出类型')
    files = diagnostic(payload, warnings) if kind == 'diagnostic' else report(payload, warnings)
    files['manifest.json'] = encoded({'schemaVersion': 1, 'kind': kind,
                                     'exportedAt': datetime.now(timezone.utc).isoformat(),
                                     'warnings': warnings,
                                     'files': [{'path': name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()} for name, data in files.items()]})
    if sum(len(data) for data in files.values()) > MAX_BUNDLE:
        raise ValueError('导出内容超过 256 MiB，请减少巡检照片')
    destination = Path(payload['destination'])
    if destination.suffix.lower() != '.zip':
        raise ValueError('请选择 ZIP 文件')
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as output:
            temporary = Path(output.name)
            os.chmod(temporary, 0o600)
        with ZipFile(temporary, 'w', compression=ZIP_DEFLATED) as archive:
            for name, data in files.items():
                archive.writestr(name, data)
        with temporary.open('rb') as source:
            os.fsync(source.fileno())
        os.replace(temporary, destination)
    finally:
        if temporary:
            temporary.unlink(missing_ok=True)
    return {'path': str(destination), 'warnings': warnings, 'files': len(files)}


if __name__ == '__main__':
    try:
        request = json.loads(sys.stdin.read(MAX_JSON + 1))
        print(json.dumps({'result': export(request)}, ensure_ascii=False, allow_nan=False))
    except Exception as exc:
        message = str(exc) if isinstance(exc, ValueError) else f'导出失败（{type(exc).__name__}），请检查记录文件和保存目录'
        print(json.dumps({'error': message}, ensure_ascii=False))
        sys.exit(1)

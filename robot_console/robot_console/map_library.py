"""地图库：把当前建图结果保存到 ~/maps/<名称>/。

保存步骤（在后台线程里做，进度通过建图状态推给网页）：
  1. map_save  FAST-LIO：调 /map_save，它把累积的稠密点云写到 pcd_path（每次覆盖同一个文件）
     stop_slam GLIM：停止进程（它退出时才写出全局优化后的地图），读 dump_dir 里的子图拼成点云
  2. copy      复制成 <名称>/map.pcd；另存控制台自己的 0.1 m 体素地图 map_voxel.pcd（小，地图管理页预览用）
  3. project   用 lidar_nav 的 pcd_to_grid 投影成 2D 栅格：map.pgm、map.yaml、map_preview.png
  4. figures   生成二维、三维、投影对比和实验图片，保存可复查的数据快照
  5. meta      写 meta.json（场景、算法、时长、轨迹长度、点数、栅格大小、对应的运行记录）
名称只允许字母、数字、_、-（防止路径穿越）；同名地图已存在时拒绝，不覆盖。
"""
import json
import logging
import os
import re
import shutil
import subprocess
import threading
import tempfile
import sqlite3
from contextlib import closing
import time

from .scan_recordings import ScanRecordings

NAME_RE = re.compile(r'^[A-Za-z0-9_-]{1,64}$')


class SaveError(Exception):
    """保存失败：code、params 由网页翻译成当前语言。"""

    def __init__(self, code, **params):
        super().__init__(code)
        self.code, self.params = code, params


def voxel_cells(points, size):
    import numpy as np

    finite = points[np.isfinite(points).all(axis=1)]
    return np.unique(np.floor(finite / size).astype(np.int64), axis=0)


def optimized_voxels(points, size):
    """Voxel centers from optimized points, in the dense map's coordinate frame."""
    return ((voxel_cells(points, size) + 0.5) * size).astype('float32')


def write_dump_clouds(directory, chunks, size):
    """Merge world-frame submaps and deduplicate preview cells without a map-sized RAM index."""
    import numpy as np

    with tempfile.TemporaryDirectory(dir=directory) as scratch, closing(
            sqlite3.connect(os.path.join(scratch, 'cells.db'))) as db:
        db.execute('CREATE TABLE cells(x INTEGER, y INTEGER, z INTEGER, PRIMARY KEY(x,y,z)) WITHOUT ROWID')

        def dense():
            for block in chunks:
                cells = voxel_cells(block, size)
                db.executemany('INSERT OR IGNORE INTO cells VALUES(?,?,?)', cells.tolist())
                yield block

        count = write_xyz_pcd_stream(os.path.join(directory, 'map.pcd'), dense())
        if not count:
            raise SaveError('glim_dump_empty', path=directory)

        def preview():
            rows = db.execute('SELECT x,y,z FROM cells ORDER BY x,y,z')
            while batch := rows.fetchmany(16384):
                yield ((np.asarray(batch) + 0.5) * size).astype(np.float32)

        return write_xyz_pcd_stream(os.path.join(directory, 'map_voxel.pcd'), preview())


def write_xyz_pcd_stream(path, chunks):
    """Write a binary PCD from bounded chunks and return its point count."""
    count = 0
    def header(n):
        return (f'VERSION 0.7\nFIELDS x y z\nSIZE 4 4 4\nTYPE F F F\nCOUNT 1 1 1\n'
                f'WIDTH {n:<20}\nHEIGHT 1\nVIEWPOINT 0 0 0 1 0 0 0\nPOINTS {n:<20}\nDATA binary\n').encode('ascii')

    with open(path, 'wb') as out:
        out.write(header(0))
        for pts in chunks:
            pts.astype('<f4', copy=False).tofile(out)
            count += len(pts)
        out.seek(0)
        out.write(header(count))
    return count


def write_xyz_pcd(path, pts):
    """把 (N, 3) float32 点写成二进制 PCD（只有 x y z）。"""
    n = len(pts)
    header = (f'# .PCD v0.7 - Point Cloud Data file format\nVERSION 0.7\nFIELDS x y z\n'
              f'SIZE 4 4 4\nTYPE F F F\nCOUNT 1 1 1\nWIDTH {n}\nHEIGHT 1\n'
              f'VIEWPOINT 0 0 0 1 0 0 0\nPOINTS {n}\nDATA binary\n')
    with open(path, 'wb') as f:
        f.write(header.encode('ascii'))
        f.write(pts.astype('<f4').tobytes())


def pcd_points(path):
    """读 PCD 头里的点数（不读数据）。"""
    with open(path, 'rb') as f:
        for _ in range(20):
            line = f.readline().decode('ascii', errors='replace')
            if line.startswith('POINTS'):
                return int(line.split()[1])
    return None


def pgm_size(path):
    """读二进制 PGM（P5）的宽、高。"""
    with open(path, 'rb') as f:
        tokens = []
        while len(tokens) < 3:
            line = f.readline()
            if not line:
                raise ValueError('Truncated PGM header')
            if not line.startswith(b'#'):
                tokens += line.split()
    return int(tokens[1]), int(tokens[2])


def write_scan_poses(recording, path):
    """Poses of the scans recorded so far (fastlio_loop_record.py index.csv) as a TUM file, one row per scan;
    returns the number of scans. The recorder may still be writing: an unfinished last line is skipped."""
    import numpy as np
    rows = []
    with open(os.path.join(recording, 'index.csv'), encoding='ascii') as f:
        for line in f:
            parts = line.split()
            if line.endswith('\n') and len(parts) == 10:
                rows.append([float(v) for v in parts])
    if not rows:
        return 0
    a = np.array(rows)
    a = a[np.argsort(a[:, 0], kind='stable')]
    a = a[np.sort(np.unique(a[:, 0], return_index=True)[1])]
    np.savetxt(path, a[:, [0, 3, 4, 5, 6, 7, 8, 9]], fmt=['%.6f'] + ['%.6f'] * 7)
    return len(a)


class MapLibrary:

    def __init__(self, cfg, node, mapping, info_fn, procs=None, *, recordings=None):
        """info_fn：无参函数，返回当前场景预设、命令等信息（写进 meta.json）。
        procs: ProcessManager, needed for SLAM profiles with save_mode 'dump' (saving stops the SLAM process).
        Where each SLAM writes its map comes from mapping.profile (console.yaml mapping.slam_profiles)."""
        self.maps_dir = os.path.expanduser(cfg.get('maps_dir', '~/maps'))
        self._node = node
        self._mapping = mapping
        self._procs = procs
        self._info_fn = info_fn
        self._recordings = recordings or ScanRecordings()
        self._lock = threading.Lock()
        self._done_evt = threading.Event()
        self._done_evt.set()
        self._job = {'state': 'idle'}       # idle / running / done / failed

    def wait_idle(self, timeout=None):
        """Wait for an in-progress map save to finish before shutting down or restarting."""
        return self._done_evt.wait(timeout)

    def map_dir(self, name):
        return os.path.join(self.maps_dir, name)

    def exists(self, name):
        # 旧的平铺地图（~/maps/<名称>.yaml）也算重名
        return os.path.exists(self.map_dir(name)) or os.path.exists(os.path.join(self.maps_dir, name + '.yaml'))

    def status(self):
        with self._lock:
            return dict(self._job)

    def dump_ready(self, slam):
        """Cheap readiness hint for the UI. The save still validates all files."""
        from . import glim_dump
        prof = self._mapping.profiles.get(slam, {})
        stack = self._procs.get(slam) if self._procs and prof.get('save_mode') == 'dump' else None
        if stack is None or stack.state() != 'exited' or stack.started_at is None:
            return False
        dump = prof['dump_dir']
        try:
            return glim_dump.fresh(dump, stack.started_at) and glim_dump.num_submaps(dump) > 0
        except (glim_dump.DumpError, ValueError):
            return False

    def start_save(self, name):
        """开始保存。名称不合法、已存在、正在保存时抛 SaveError（由接口返回 4xx）。"""
        if not NAME_RE.fullmatch(name or ''):
            raise SaveError('invalid_map_name', name=name)
        if self.exists(name):
            raise SaveError('map_exists', name=name)
        with self._lock:
            if self._job['state'] == 'running':
                raise SaveError('save_busy', name=self._job.get('name'))
            source = self._recordings.capture(self._mapping.save_source)
            first = 'stop_slam' if source['profile']['save_mode'] == 'dump' else 'map_save'
            self._job = {'state': 'running', 'name': name, 'step': first, 'started': time.time()}
            self._done_evt.clear()
            try:
                threading.Thread(target=self._run, args=(name, source), daemon=True).start()
            except RuntimeError:
                self._recordings.release(source)
                self._job['state'] = 'failed'
                self._done_evt.set()
                raise

    def _step(self, step):
        with self._lock:
            self._job['step'] = step

    def _run(self, name, source):
        from .atomic_rename import rename_noreplace
        final = self.map_dir(name)
        published = None
        try:
            os.makedirs(self.maps_dir, exist_ok=True)
            with tempfile.TemporaryDirectory(prefix='.map-save-', dir=self.maps_dir) as stage:
                result = self._save(name, stage, source)
                if self.exists(name):
                    raise SaveError('map_exists', name=name)
                try:
                    rename_noreplace(stage, final)
                except FileExistsError:
                    raise SaveError('map_exists', name=name)
            if result.pop('_has_recording', False):
                published = name
            result['dir'] = final
            run_error = None
            if source['run']:
                try:
                    self._mapping.add_map_to_run(name, source['run'])
                except Exception as e:
                    # Publication succeeded; keep the map usable and expose the separate run-link failure.
                    run_error = repr(e)
            result['run_error'] = run_error
            outcome = dict(state='done', result=result)
        except SaveError as e:
            outcome = dict(state='failed', code=e.code, params=e.params)
        except Exception as e:
            outcome = dict(state='failed', code='save_error', params={'reason': repr(e)})
        try:
            self._recordings.release(source, published)
        except OSError as exc:
            logging.getLogger(__name__).exception('Cannot mark the scan recording as used')
            if published:
                result['scan_error'] = str(exc)
        with self._lock:
            self._job.update(outcome, finished=time.time())
            self._done_evt.set()

    def _save_from_service(self, prof, d):
        """FAST-LIO: /map_save writes the dense map to pcd_path, which is copied into the map folder."""
        t_req = time.time()
        r = self._node.call_trigger(prof['service'], prof['timeout'])
        if r['code'] != 'service_ok':
            raise SaveError(r['code'], **r['params'])
        pcd = prof['pcd_path']
        if not os.path.exists(pcd) or os.path.getmtime(pcd) < t_req - 1:
            raise SaveError('pcd_missing', path=pcd)
        self._step('copy')
        shutil.copy2(pcd, os.path.join(d, 'map.pcd'))

    def _save_from_dump(self, slam, prof, d, source):
        """GLIM: the globally optimized map exists only after the process exits. Stop it (the stop hook in
        main.py also swaps the run's est.tum for the optimized trajectory), then merge the dumped submaps."""
        from . import glim_dump
        s = self._procs.get(slam) if self._procs else None
        if s is None or s.started_at is None or s.generation != source['generation']:
            raise SaveError('slam_not_running', name=slam)
        if s.state() == 'running':
            self._procs.stop(slam, expected_generation=source['generation'])
        dump = prof['dump_dir']
        if s.state() != 'exited' or s.generation != source['generation'] or not glim_dump.fresh(dump, s.started_at):
            raise SaveError('glim_dump_missing', path=dump)
        self._step('copy')
        try:
            voxels = write_dump_clouds(d, glim_dump.point_chunks(dump), source['voxel'])
        except glim_dump.DumpError as e:
            raise SaveError(e.code, **e.params)
        # keep GLIM's own trajectories next to the map (small text files) for later checks
        out = os.path.join(d, 'data', 'glim')
        os.makedirs(out, exist_ok=True)
        for f in ('traj_imu.txt', 'odom_imu.txt', 'traj_lidar.txt', 'odom_lidar.txt', 'graph.txt'):
            if os.path.isfile(os.path.join(dump, f)):
                shutil.copy2(os.path.join(dump, f), os.path.join(out, f))
        if s.generation != source['generation']:
            raise SaveError('glim_dump_missing', path=dump)
        return voxels

    def _save(self, name, d, source):
        # 1. 让 SLAM 写出稠密地图，复制成 <名称>/map.pcd
        prof, slam = source['profile'], source['slam']
        if self._mapping.generation(slam) != source['generation']:
            raise SaveError('slam_not_running', name=slam)
        if prof['save_mode'] == 'dump':
            voxel_count = self._save_from_dump(slam, prof, d, source)
            map_frame = 'glim_map'          # GLIM's optimized world frame (= glim_odom at the start)
        else:
            self._save_from_service(prof, d)
            if self._mapping.generation(slam) != source['generation']:
                raise SaveError('slam_not_running', name=slam)
            voxels = source.pop('preview')
            voxel_count = len(voxels)
            write_xyz_pcd(os.path.join(d, 'map_voxel.pcd'), voxels)
            del voxels
            map_frame = prof['frame']

        # 2. 另存体素预览
        self._step('copy')
        st = source
        self._mapping.export_source(os.path.join(d, 'data'), st['run'])
        # 地图发布成功后才把临时扫描引用转换成正式标记。
        recording = source['info'].get('input_recording')
        scan_error = None
        if recording:
            try:
                os.makedirs(os.path.join(d, 'data'), exist_ok=True)
                if not write_scan_poses(recording, os.path.join(d, 'data', 'scan_poses.tum')):
                    raise ValueError('No complete raw scan poses')
            except (OSError, ValueError) as exc:
                recording = None
                scan_error = str(exc)

        # 3. 投影成 2D 栅格（失败时 3D 地图仍然保留，meta 里 grid 为 null）
        self._step('project')
        grid, project_error = None, None
        try:
            p = subprocess.run(['ros2', 'run', 'lidar_nav', 'pcd_to_grid', os.path.join(d, 'map.pcd'),
                                os.path.join(d, 'map')],
                               stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300)
            if p.returncode != 0:
                project_error = (p.stderr.strip().splitlines() or ['exit code %d' % p.returncode])[-1]
            else:
                w, h = pgm_size(os.path.join(d, 'map.pgm'))
                res = 0.05
                with open(os.path.join(d, 'map.yaml'), encoding='utf-8') as f:
                    for line in f:
                        if line.startswith('resolution:'):
                            res = float(line.split(':')[1])
                grid = {'width': w, 'height': h, 'resolution': res,
                        'size_m': [round(w * res, 2), round(h * res, 2)]}
        except (OSError, subprocess.TimeoutExpired) as e:
            project_error = repr(e)

        # 4. 先归档预览，再独立生成成果图及完整图片清单。
        # 出图失败不删除原始点云；接口兼容旧地图的预览位置。
        self._step('figures')
        preview = os.path.join(d, 'map_preview.png')
        if os.path.isfile(preview):
            os.makedirs(os.path.join(d, 'figures', '2d'), exist_ok=True)
            shutil.move(preview, os.path.join(d, 'figures', '2d', 'map_preview.png'))
        figures_error = None
        try:
            import sys
            p = subprocess.run([sys.executable, '-m', 'robot_console.map_figures', d],
                               stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=180)
            if p.returncode:
                figures_error = (p.stderr.strip().splitlines() or ['figure export failed'])[-1]
        except (OSError, subprocess.TimeoutExpired) as e:
            figures_error = repr(e)
        # 5. meta.json，并在运行记录里登记这张地图
        self._step('meta')
        dump = prof['save_mode'] == 'dump'
        meta = {
            'name': name, 'created': time.strftime('%Y-%m-%d %H:%M:%S'), 'algorithm': prof['algorithm'],
            'slam': slam, 'frame': map_frame, 'run': st['run'], **source['info'],
            'duration': st['duration'], 'length': st['length'], 'extent': st['extent'],
            'points': pcd_points(os.path.join(d, 'map.pcd')), 'voxels': voxel_count, 'voxel_size': st['voxel'],
            'grid': grid, 'project_error': project_error, 'figures_error': figures_error,
            'files': {'map.pcd': ('GLIM 全局优化后的子图点云' if dump else f'{prof["algorithm"]} 稠密点云'),
                      'map_voxel.pcd': '0.1 m 体素预览',
                      'map.pgm / map.yaml': '2D 栅格（Nav2 map_server 格式）',
                      'figures/': '2D、3D、投影对比及实验数据图片',
                      'data/': '保存时刻轨迹快照、CSV 和统计数据'
                               + ('；data/glim/ 为 GLIM 输出的轨迹' if dump else '')},
        }
        # only a recording whose poses were stored with the map counts (see step 2)
        meta.pop('input_recording', None)
        if scan_error:
            meta['scan_error'] = scan_error
        if recording:
            meta['input_recording'] = recording
            meta['files']['data/'] += '; data/scan_poses.tum: pose of every recorded raw scan'
        with open(os.path.join(d, 'meta.json'), 'w', encoding='utf-8') as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        return {'_has_recording': bool(recording), 'scan_error': scan_error,
                'dir': d, 'points': meta['points'], 'voxels': meta['voxels'], 'grid': grid,
                'project_error': project_error, 'figures_error': figures_error, 'run': st['run']}

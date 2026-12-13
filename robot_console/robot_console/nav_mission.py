"""Navigation missions (step 3b): goals sent one after another with NavigateToPose, each with its own result
and metrics (same definitions as lidar_nav/nav_goals.py), plus a run record for the evaluation page.

Per goal:
  result       succeeded / aborted / canceled / rejected / timeout
  time         seconds from dispatch to result, using the clock selected at mission start
  path         distance driven, accumulated from ground truth (from map -> base_link without ground truth)
  goal_error   ground-truth position SETTLE s after the result vs the goal (m), and the yaw error (deg)
  loc_error    localization estimate (map -> base_link, AMCL + odometry) vs ground truth at the same moment
  recoveries   Nav2's number_of_recoveries in the last feedback
  clearance    smallest distance from base_link to a laser point (/scan) while driving to this goal

Run folder ~/runs/nav_<time>/:
  run.json        map, scene, Nav2 parameter variant, speed, ground-truth origin, goals with results, summary
  goals.csv       one row per goal
  amcl.csv        every /amcl_pose with the ground truth nearest in time and the error (AMCL error curve)
  track.csv       10 Hz: ground truth, map -> base_link estimate, clearance
  path.png, amcl_error.png  written by nav_figures.py when the mission ends

Ground truth (/ground_truth, Gazebo world frame) is moved into the map frame with the world pose of the map
origin, see map_origin(). Without it the ground-truth columns stay empty and the errors are null.
"""
import csv
import json
import logging
import math
import os
import re
import subprocess
import sys
import threading
import time
import xml.etree.ElementTree as ET
from collections import deque
from pathlib import Path

from geometry_msgs.msg import PoseWithCovarianceStamped
from nav_msgs.msg import Odometry
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy

from .record_io import RecordIO

LOG = logging.getLogger(__name__)

SETTLE = 0.5            # s to wait after a result before measuring the arrival error (robot comes to rest)
TICK = 0.1              # s, sampling period of track.csv / clearance / timeout check
MAX_GOALS = 200
GOAL_COLUMNS = ['index', 'x', 'y', 'yaw', 'result', 'time_s', 'path_m', 'goal_error_m', 'goal_yaw_error_deg',
                'loc_error_m', 'recoveries', 'min_clearance_m', 'speed_scale']
RUN_ID_RE = re.compile(r'[A-Za-z0-9_-]{1,80}')


class NavMissionEstopError(RuntimeError):
    """A navigation start was rejected while the physical stop gate was active."""


def _wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


def _quat_yaw(qx, qy, qz, qw):
    return math.atan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz))


def _round(v, n=3):
    return None if v is None or not math.isfinite(v) else round(v, n)


# ---------------- Where the map frame is in the Gazebo world ----------------

def _tum_rows(path, limit=None):
    with open(path, encoding='utf-8') as f:
        for i, line in enumerate(f):
            if limit is not None and i >= limit:
                return
            parts = line.split()
            if len(parts) == 8:
                yield [float(v) for v in parts]


def origin_from_run(run_dir):
    """World pose of the map frame from the map's own mapping run: T_world_map = T_world_base * inv(T_map_base)
    at the first SLAM pose (est.tum is in camera_init = map frame, gt.tum in the world frame)."""
    est = next(_tum_rows(run_dir / 'est.tum', 1), None)
    if est is None:
        return None
    t0 = est[0]
    best = None
    for row in _tum_rows(run_dir / 'gt.tum'):
        if best is None or abs(row[0] - t0) < abs(best[0] - t0):
            best = row
        elif row[0] > t0 + 1.0:
            break
    if best is None or abs(best[0] - t0) > 0.5:
        return None
    ey, gy = _quat_yaw(*est[4:8]), _quat_yaw(*best[4:8])
    yaw = _wrap(gy - ey)
    c, s = math.cos(yaw), math.sin(yaw)
    x = best[1] - (c * est[1] - s * est[2])
    y = best[2] - (s * est[1] + c * est[2])
    return x, y, yaw


def world_spawn_info(world_file):
    """{'world': world_name, 'model': model_name, 'pose': (x, y, z, roll, pitch, yaw)} from a world SDF."""
    root = ET.parse(world_file).getroot()
    world_el = root if root.tag == 'world' else root.find('world')
    world_name = (world_el.attrib.get('name') if world_el is not None else None) or ''
    for inc in root.iter('include'):
        uri = (inc.findtext('uri') or '').strip()
        if uri.rstrip('/').endswith('sim_robot'):
            v = [float(t) for t in (inc.findtext('pose') or '0 0 0 0 0 0').split()]
            v += [0.0] * (6 - len(v))
            model_name = (inc.findtext('name') or '').strip() or 'sim_robot'
            return {'world': world_name, 'model': model_name, 'pose': tuple(v[:6])}
    return None


def origin_from_world(world_file):
    """Spawn pose of the robot (<include> of model://sim_robot) in a world SDF."""
    info = world_spawn_info(world_file)
    if info is None:
        return None
    v = info['pose']
    return v[0], v[1], v[5]


def world_file(sim_cmd):
    """World SDF used by the running simulation (world:= argument, same resolution as sim.launch.py)."""
    arg = next((a for a in sim_cmd or [] if isinstance(a, str) and a.startswith('world:=')), None)
    name = arg.split(':=', 1)[1] if arg else 'indoor_office.sdf'
    if os.path.isabs(name):
        return Path(name)
    from ament_index_python.packages import get_package_share_directory
    return Path(get_package_share_directory('sim_robot')) / 'worlds' / name


def map_origin(meta, runs_dir, sim_cmd):
    """((x, y, yaw) of the map origin in the world, source text) or (None, None)."""
    run = meta.get('run') if isinstance(meta, dict) else None
    # A world generated from the map (map_scene.py) has world frame = map frame; the mapping run's ground truth
    # (if any) belongs to another world
    if isinstance(meta, dict) and meta.get('scene_source') == 'generated':
        run = None
    if isinstance(run, str) and RUN_ID_RE.fullmatch(run):
        try:
            o = origin_from_run(Path(runs_dir).expanduser() / run)
            if o:
                return o, f'mapping run {run}'
        except (OSError, ValueError):
            pass
    try:
        path = world_file(sim_cmd)
        o = origin_from_world(path)
        if o:
            return o, f'spawn pose in {path.name}'
    except (OSError, ValueError, ET.ParseError, LookupError):
        pass
    return None, None


# ---------------- Missions ----------------

class NavMission:

    def __init__(self, node, navdata, cfg, *, batch_aborted=lambda: False):
        """cfg: navigation section of console.yaml plus runs_dir and gt_topic from the mapping section."""
        self.node, self.nav = node, navdata
        self.runs_dir = Path(cfg.get('runs_dir') or '~/runs').expanduser()
        self.timeout = float(cfg.get('goal_timeout', 240.0))
        self.gt_topic = cfg.get('gt_topic') or None
        self.lock = threading.RLock()
        self._dispatch_lock = threading.Lock()  # Never held across archive I/O.
        self._estop = None  # (fenced token, sim time, wall time)
        self._stop_epoch = 0
        self._stop_requests = set()  # One ticket per caller, even when fencing the same mission.
        self._batch_aborted = batch_aborted
        self.m = None                  # current or last mission
        self.token = 0
        self.origin = None             # world pose of the map frame for the running mission
        self.gt = deque(maxlen=400)    # (t, x, y, yaw) in the map frame, ~4 s at 100 Hz
        self.last_gt_world = None      # (wall_t, x, y, z, qx, qy, qz, qw) latest world pose
        self._samples = None
        self.files = {}
        self.ticks = 0
        self._last_sim = None
        gt_qos = QoSProfile(depth=50, history=HistoryPolicy.KEEP_LAST, reliability=ReliabilityPolicy.BEST_EFFORT)
        amcl_qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE,
                              durability=DurabilityPolicy.TRANSIENT_LOCAL)
        if self.gt_topic:
            node.create_subscription(Odometry, self.gt_topic, self._on_gt, gt_qos)
        node.create_subscription(PoseWithCovarianceStamped, '/amcl_pose', self._on_amcl, amcl_qos)
        node.create_timer(TICK, self._tick)

    def _now(self):
        # Keep the mission's clock domain. A stale /clock freezes elapsed time.
        if self._last_sim is None:
            return time.time()  # Same epoch as wall-stamped AMCL samples.
        sample = self.node.sim_now()
        if sample is not None:
            self._last_sim = max(self._last_sim, sample)
        return self._last_sim

    def _running(self):
        return (self.m is not None and self.m['state'] == 'running'
                and (self._estop is None or self._estop[0] != self.m['token']))

    # ---------------- Start / cancel / stop ----------------

    def start(self, goals, ctx, speed, *, epoch=None):
        """goals: [(x, y, yaw)] in the map frame (already validated). ctx: run.json fields from the server,
        including 'origin' / 'origin_source'. speed(): current speed multiplier."""
        epoch = self.admit(epoch)
        with self.lock:
            with self._dispatch_lock:
                self._check_admission(epoch)
                if ctx.get('batch') and self._batch_aborted():
                    raise NavMissionEstopError('batch was stopped')
                self.token += 1
                token = self.token
            if self.m and self.m['state'] == 'running':
                self.nav.cancel_goal()
                self._finish('preempted')
            self._last_sim = self.node.sim_now()
            t0 = self._last_sim if self._last_sim is not None else time.time()
            stamp = time.strftime('%Y%m%d_%H%M%S')
            run_id, n = f'nav_{stamp}', 2
            while (self.runs_dir / run_id).exists():
                run_id, n = f'nav_{stamp}_{n}', n + 1
            folder = self.runs_dir / run_id
            folder.mkdir(parents=True)
            self.origin = ctx.get('origin')
            self.gt.clear()
            self.m = {
                'token': token, 'id': run_id, 'dir': folder, 'state': 'running', 'index': 0, 'cancel': False,
                't0': t0, 'speed': speed,
                'goals': [{'index': i + 1, 'x': x, 'y': y, 'yaw': yaw, 'result': None, 'state': 'waiting'}
                          for i, (x, y, yaw) in enumerate(goals)],
                'amcl': {'n': 0, 'sum': 0.0, 'sq': 0.0, 'max': 0.0},
                'info': {'id': run_id, 'type': 'navigation', 'started': time.strftime('%Y-%m-%d %H:%M:%S'),
                         'ended': None, 'state': 'running',
                         'clock': 'sim' if self._last_sim is not None else 'wall',
                         'goal_timeout': self.timeout, 'settle': SETTLE,
                         **{k: v for k, v in ctx.items() if k not in ('origin', 'origin_source')},
                         'ground_truth': ({'topic': self.gt_topic, 'origin': [round(v, 4) for v in self.origin],
                                           'source': ctx.get('origin_source')} if self.origin else None),
                         'files': {'goals.csv': 'per-goal results', 'amcl.csv': 'AMCL pose vs ground truth',
                                   'track.csv': '10 Hz ground truth, estimate and clearance',
                                   'path.png': 'path over the map', 'amcl_error.png': 'AMCL error over time'}},
            }
            self.files = {}
            try:
                for key, header in (('amcl', ['t', 'goal', 'amcl_x', 'amcl_y', 'amcl_yaw', 'gt_x', 'gt_y', 'gt_yaw',
                                              'error_xy', 'error_yaw_deg']),
                                    ('track', ['t', 'goal', 'gt_x', 'gt_y', 'gt_yaw', 'est_x', 'est_y', 'est_yaw',
                                               'clearance'])):
                    f = open(folder / f'{key}.csv', 'w', newline='', encoding='utf-8')
                    w = csv.writer(f)
                    self.files[key] = (f, w)
                    w.writerow(header)
                    f.flush()
                self._write()
                self._samples = RecordIO(LOG)
            except (OSError, RuntimeError):
                self.m['state'] = self.m['info']['state'] = 'failed'
                try:
                    self._close_files()
                except OSError as exc:
                    LOG.warning('Could not close the navigation files: %s', exc)
                raise
        self._send(token, 0)
        self.admit(epoch)  # A stop during setup must not look like an accepted command.
        return self.status()

    def _check_admission(self, epoch):
        if self._stop_requests or (epoch is not None and epoch != self._stop_epoch):
            raise NavMissionEstopError('navigation command interrupted by emergency stop')

    def admit(self, epoch=None):
        """Check before waiting for setup/locks, then revalidate at admission."""
        with self._dispatch_lock:
            self._check_admission(epoch)
            return self._stop_epoch

    def request_estop(self):
        """Close admission and fence callbacks without acquiring the archive lock."""
        with self._dispatch_lock:
            self._stop_epoch += 1
            ticket = self._stop_epoch
            if not self._stop_requests:
                try:
                    sim = self.node.sim_now() if self.token else None
                except Exception:
                    sim = None
                self._estop = (self.token, sim, time.time())
            self._stop_requests.add(ticket)
            return ticket

    def finish_estop(self, ticket):
        try:
            with self.lock:
                with self._dispatch_lock:
                    if ticket not in self._stop_requests:
                        return False
                    token, sim, wall = self._estop
                if not self.m or self.m['token'] != token or self.m['state'] != 'running':
                    return False
                g = self.m['goals'][self.m['index']]
                if g['state'] == 'active':
                    end = wall if self._last_sim is None else max(sim if sim is not None else self._last_sim, self._last_sim)
                    g['time_s'] = _round(max(0, end - g['_t0']), 2)
                self._finish('canceled')
                return True
        finally:
            with self._dispatch_lock:
                self._stop_requests.discard(ticket)

    def estop(self):
        ticket = self.request_estop()
        try:
            self.nav.cancel_goal()
        except Exception:
            try:
                self.finish_estop(ticket)
            except Exception as exc:
                self.node.get_logger().warn(f'Could not finalize the navigation run: {exc}')
            raise
        return self.finish_estop(ticket)

    def cancel(self):
        """Stop the mission after cancelling the current goal. False when no mission runs."""
        with self.lock:
            if not self._running():
                return False
            self.m['cancel'] = True
            goal = self.m['goals'][self.m['index']]
            if goal['state'] in ('waiting', 'done'):
                self._finish('canceled')
            else:
                self.nav.cancel_goal()
            return True

    def stop(self, reason='stopped'):
        """Navigation stopped or restarted: close the record (pending callbacks are ignored)."""
        with self.lock:
            if self._running():
                try:
                    self.nav.cancel_goal()
                finally:
                    self._finish(reason)

    # ---------------- Goal sequence ----------------

    def _current(self, token, index):
        return self._running() and self.m['token'] == token and self.m['index'] == index

    def _send(self, token, index):
        with self.lock:
            if not self._current_token(token):
                return
            with self._dispatch_lock:
                if not self._current_token(token):
                    return
                if not (self.m['info'].get('batch') and self._batch_aborted()):
                    self._dispatch(token, index)
                    return
            self._finish('canceled')

    def _current_token(self, token):
        return self._running() and self.m['token'] == token and not self.m['cancel']

    def _dispatch(self, token, index):
        self.m['index'] = index
        g = self.m['goals'][index]
        g.update(state='active', _t0=self._now(), _path=0.0, _last=None, _clear=math.inf, _timed_out=False,
                 speed_scale=self.m['speed']())
        x, y, yaw = g['x'], g['y'], g['yaw']
        aborted = self._batch_aborted if self.m['info'].get('batch') else None
        self.nav.send_goal(x, y, yaw, on_done=lambda state, info: self._done(token, index, state, info),
                           aborted=aborted)

    def _done(self, token, index, state, info):
        with self.lock:
            if not self._current(token, index):
                return
            g = self.m['goals'][index]
            g['time_s'] = _round(self._now() - g['_t0'], 2)
            g['recoveries'] = (info.get('feedback') or {}).get('recoveries', 0)
            g['result'] = 'timeout' if state == 'canceled' and g['_timed_out'] else state
            g['state'] = 'settling'
        threading.Timer(SETTLE, self._settled, (token, index)).start()

    def _settled(self, token, index):
        with self.lock:
            if not self._current(token, index):
                return
            g = self.m['goals'][index]
            gt = self.gt[-1] if self.gt else None
            est = self.nav.robot_pose()
            if gt:
                g['goal_error_m'] = _round(math.hypot(gt[1] - g['x'], gt[2] - g['y']))
                g['goal_yaw_error_deg'] = _round(math.degrees(abs(_wrap(gt[3] - g['yaw']))), 1)
            if gt and est:
                g['loc_error_m'] = _round(math.hypot(gt[1] - est[0], gt[2] - est[1]))
            g['path_m'] = _round(g['_path'], 2)
            g['min_clearance_m'] = _round(g['_clear'])
            g['state'] = 'done'
            if self.m['cancel'] or g['result'] == 'canceled':
                self._finish('canceled')
                return
            if index + 1 >= len(self.m['goals']):
                self._finish('finished')
                return
            try:
                self._write()
            except OSError as exc:
                self._record_failure(exc)
                self._finish('failed')
                return
        self._send(token, index + 1)

    def _finish(self, state):
        """Close the running mission (lock held)."""
        m = self.m
        m['state'] = state
        for g in m['goals']:
            if g['state'] in ('active', 'settling'):
                g['state'] = 'done'
                g['result'] = g['result'] or ('canceled' if state == 'canceled' else state)
                g['path_m'] = _round(g.get('_path'), 2)
                g['min_clearance_m'] = _round(g.get('_clear'))
        m['info'].update(state=state, ended=time.strftime('%Y-%m-%d %H:%M:%S'))
        if self._samples is not None:
            self._samples.shutdown()
            failure = self._samples.errors.get(str(m['dir']))
            self._samples = None
            if failure:
                self._record_failure(failure)
        try:
            self._close_files()
        except OSError as exc:
            self._record_failure(exc)
        try:
            self._write()
        except OSError as exc:
            self._record_failure(exc)
        if m['info'].get('recording_error'):
            return
        folder = str(m['dir'])
        threading.Thread(target=self._figures, args=(folder,), daemon=True).start()

    def _record_failure(self, exc):
        m = self.m
        m['info']['recording_error'] = str(exc)
        if m['state'] == 'finished':
            m['state'] = m['info']['state'] = 'failed'
        LOG.error('Navigation record %s incomplete: %s', m['id'], exc)

    def _sample(self, key, row, flush=False):
        # 回调仅入队；追加和定期刷新由同一写线程排序，收尾时先排空再关文件。
        stream, writer = self.files[key]
        amcl = self.files['amcl'][0]

        def append():
            writer.writerow(row)
            if flush:
                stream.flush()
                amcl.flush()

        self._samples.submit(str(self.m['dir']), append, size=sum(len(str(value)) for value in row) + len(row))

    def _close_files(self):
        files, self.files = self.files, {}
        first_error = None
        for stream, _ in files.values():
            try:
                stream.close()
            except OSError as exc:
                first_error = first_error or exc
        if first_error:
            raise first_error

    def _figures(self, folder):
        try:
            p = subprocess.run([sys.executable, '-m', 'robot_console.nav_figures', folder],
                               stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120)
            if p.returncode:
                self.node.get_logger().warn(f'导航记录作图失败：{p.stderr.strip()[-300:]}')
        except (OSError, subprocess.SubprocessError) as e:
            self.node.get_logger().warn(f'导航记录作图失败：{e!r}')

    # ---------------- Samples ----------------

    def latest_gt_world(self):
        with self.lock:
            return self.last_gt_world

    def _on_gt(self, msg):
        p, q = msg.pose.pose.position, msg.pose.pose.orientation
        with self.lock:
            self.last_gt_world = (time.monotonic(), p.x, p.y, p.z, q.x, q.y, q.z, q.w)
            if not self._running() or self.origin is None:
                return
            sx, sy, syaw = self.origin
            c, s = math.cos(-syaw), math.sin(-syaw)
            dx, dy = p.x - sx, p.y - sy
            x, y = c * dx - s * dy, s * dx + c * dy
            t = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
            self.gt.append((t, x, y, _wrap(_quat_yaw(q.x, q.y, q.z, q.w) - syaw)))
            g = self.m['goals'][self.m['index']]
            if g['state'] == 'active':
                if g['_last'] is not None:
                    g['_path'] += math.hypot(x - g['_last'][0], y - g['_last'][1])
                g['_last'] = (x, y)

    def _on_amcl(self, msg):
        with self.lock:
            if not self._running() or 'amcl' not in self.files:
                return
            p, q = msg.pose.pose.position, msg.pose.pose.orientation
            t = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
            yaw = _quat_yaw(q.x, q.y, q.z, q.w)
            gt = min(self.gt, key=lambda r: abs(r[0] - t)) if self.gt else None
            row = [f'{t - self.m["t0"]:.3f}', self.m['index'] + 1, f'{p.x:.4f}', f'{p.y:.4f}', f'{yaw:.4f}']
            if gt and abs(gt[0] - t) < 0.2:
                err = math.hypot(p.x - gt[1], p.y - gt[2])
                a = self.m['amcl']
                a['n'] += 1
                a['sum'] += err
                a['sq'] += err * err
                a['max'] = max(a['max'], err)
                row += [f'{gt[1]:.4f}', f'{gt[2]:.4f}', f'{gt[3]:.4f}', f'{err:.4f}',
                        f'{math.degrees(abs(_wrap(yaw - gt[3]))):.2f}']
            else:
                row += [''] * 5
            self._sample('amcl', row)

    def _tick(self):
        with self.lock:
            if not self._running() or 'track' not in self.files:
                return
            g = self.m['goals'][self.m['index']]
            if g['state'] != 'active':
                return
            now = self._now()
            gt = self.gt[-1] if self.gt else None
        est = self.nav.robot_pose()           # TF lookups outside the lock
        clear = self.nav.clearance()
        with self.lock:
            if not self._running() or self.m['goals'][self.m['index']] is not g or g['state'] != 'active':
                return
            if clear is not None:
                g['_clear'] = min(g['_clear'], clear)
            if gt is None and est is not None:          # no ground truth: path from the estimate
                if g['_last'] is not None:
                    g['_path'] += math.hypot(est[0] - g['_last'][0], est[1] - g['_last'][1])
                g['_last'] = (est[0], est[1])
            row = [f'{now - self.m["t0"]:.3f}', g['index']]
            row += [f'{v:.4f}' for v in gt[1:]] if gt else [''] * 3
            row += [f'{v:.4f}' for v in est] if est else [''] * 3
            row.append('' if clear is None else f'{clear:.3f}')
            if now - g['_t0'] > self.timeout and not g['_timed_out']:
                g['_timed_out'] = True
                self.nav.cancel_goal()  # Cannot cancel the successor between the identity check and dispatch.
            self.ticks += 1
            self._sample('track', row, flush=self.ticks % 20 == 0)

    # ---------------- Record ----------------

    @staticmethod
    def _public(g):
        return {k: v for k, v in g.items() if not k.startswith('_')}

    def _summary(self):
        goals = [g for g in self.m['goals'] if g['result']]
        ok = [g for g in goals if g['result'] == 'succeeded']
        a = self.m['amcl']

        def stat(key, rows, fn):
            vals = [g[key] for g in rows if g.get(key) is not None]
            return _round(fn(vals)) if vals else None
        return {
            'goals': len(self.m['goals']), 'finished': len(goals), 'succeeded': len(ok),
            'success_rate': _round(len(ok) / len(goals), 3) if goals else None,
            'total_time_s': _round(sum(g.get('time_s') or 0 for g in goals), 1),
            'total_path_m': _round(sum(g.get('path_m') or 0 for g in goals), 2),
            'mean_goal_error_m': stat('goal_error_m', ok, lambda v: sum(v) / len(v)),
            'max_goal_error_m': stat('goal_error_m', ok, max),
            'min_clearance_m': stat('min_clearance_m', goals, min),
            'recoveries': sum(g.get('recoveries') or 0 for g in goals),
            'amcl_error': ({'samples': a['n'], 'mean_m': _round(a['sum'] / a['n']),
                            'rmse_m': _round(math.sqrt(a['sq'] / a['n'])), 'max_m': _round(a['max'])}
                           if a['n'] else None),
        }

    def _write(self):
        m = self.m
        info = {**m['info'], 'summary': self._summary(), 'goals': [self._public(g) for g in m['goals']]}
        tmp = m['dir'] / 'run.json.tmp'
        tmp.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding='utf-8')
        goals_tmp = m['dir'] / 'goals.csv.tmp'
        with open(goals_tmp, 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(GOAL_COLUMNS)
            for g in m['goals']:
                w.writerow(['' if g.get(k) is None else g.get(k) for k in GOAL_COLUMNS])

        os.replace(goals_tmp, m['dir'] / 'goals.csv')
        os.replace(tmp, m['dir'] / 'run.json')

    def status(self):
        with self.lock:
            m = self.m
            if m is None:
                return None
            out = {'id': m['id'], 'state': m['state'], 'index': m['index'], 'total': len(m['goals']),
                   'has_gt': bool(m['info']['ground_truth']),
                   'localizer': m['info'].get('localizer', 'amcl'),
                   'batch': m['info'].get('batch'),
                   'goals': [self._public(g) for g in m['goals']], 'summary': self._summary()}
            g = m['goals'][m['index']]
            if m['info'].get('recording_error'):
                out['recording_error'] = m['info']['recording_error']
            if self._running() and g['state'] == 'active':
                out['live'] = {'path_m': _round(g['_path'], 2), 'clearance_m': _round(g['_clear']),
                               'elapsed_s': _round(self._now() - g['_t0'], 1)}
            return out

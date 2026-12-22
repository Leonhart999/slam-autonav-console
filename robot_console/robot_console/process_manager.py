"""进程管理：启动、停止 stacks.yaml 里列出的命令（仿真、建图、导航等）。

之前写 shell 脚本时踩过的坑，在这里统一处理：
  - 每个进程放在单独的进程组里（start_new_session），停止时对整个组发信号。
    只结束 ros2 launch 外壳会留下残余节点（之前多出过一个 static_transform_publisher）。
  - 标准输入接 /dev/null，避免后台进程读终端时收到 SIGTTIN 被挂起。
  - 停止前可以先调用服务（FAST-LIO 的 /map_save），保证地图在退出前存好。
  - 正在运行的进程组记在 <log_dir>/.running_<端口>.json 里（每个端口一个，测试用的控制台互不影响）。
    控制台如果没正常退出（窗口被强行关掉、退出时又按了一次 Ctrl+C），这些进程会留在后台；
    下次启动时按记录把它们停掉。
    2026-11-04 就出过这个问题：上次残留的 FAST-LIO 和新启动的同时发布 /Odometry，建图页的地图来回跳。
"""
from concurrent.futures import Future, TimeoutError
from contextlib import ExitStack
import json
import os
import signal
import subprocess
import threading
import time


_TERM_WAIT = 5
_KILL_WAIT = 2
_REAP_WAIT = 5
_HOOK_GRACE = 30


def _group_alive(pgid):
    if pgid <= 1 or pgid == os.getpgrp():
        return False
    try:
        os.killpg(pgid, 0)          # 信号 0 不做任何事，只检查进程组里还有没有进程
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def _signal_group(pgid, finished, result=None, sigint_wait=10):
    """SIGINT → SIGTERM → SIGKILL，每一步都发给整个进程组，直到 finished() 为真。
    返回没能按时退出的记录 [{'code': 'signal_timeout', ...}]。
    result (dict, optional) receives 'stage': the last signal sent ('sigint' / 'sigterm' / 'sigkill'),
    or None when the group was already gone before the first signal.
    sigint_wait: seconds to wait after SIGINT (stacks.yaml stop_timeout; GLIM optimizes and writes its map then)."""
    msgs = []
    for sig, wait in ((signal.SIGINT, sigint_wait), (signal.SIGTERM, _TERM_WAIT), (signal.SIGKILL, _KILL_WAIT)):
        if finished():  # The group may have gone away during the hook or between stages.
            break
        try:
            os.killpg(pgid, sig)
        except ProcessLookupError:
            break
        if result is not None:
            result['stage'] = signal.Signals(sig).name.lower()
        deadline = time.monotonic() + wait
        while time.monotonic() < deadline:
            if finished():
                break
            time.sleep(0.2)
        else:
            msgs.append({'code': 'signal_timeout',
                         'params': {'signal': signal.Signals(sig).name, 'wait': wait}})
            continue
        break
    return msgs


def _is_our_group(pgid, cmd):
    """进程组 pgid 是不是记录里的那个命令启动的（防止进程号被别的程序重用后误杀）。

    组长还在：它的命令行末尾必须和记录的命令一致（ros2 是 Python 脚本，实际命令行前面多了解释器）。
    组长已经退出、组里还有进程：Linux 不会把仍在使用的进程组号分配给新进程，所以一定是原来那一组。
    """
    try:
        with open(f'/proc/{pgid}/cmdline', 'rb') as f:
            actual = f.read().decode(errors='replace').split('\0')[:-1]
    except FileNotFoundError:
        return True
    except OSError:
        return False
    tail = cmd[1:]
    return (not tail or actual[-len(tail):] == tail) and \
        any(os.path.basename(a) == os.path.basename(cmd[0]) for a in actual)


def merge_args(cmd, extra):
    """在命令后面加参数（来自场景预设）。name:=value 形式的参数替换命令里同名的那一个，其余追加在末尾。"""
    cmd = list(cmd)
    for arg in extra or []:
        key = arg.split(':=', 1)[0] + ':=' if ':=' in arg and not arg.startswith('-') else None
        hit = next((i for i, a in enumerate(cmd) if key and a.startswith(key)), None)
        if hit is None:
            cmd.append(arg)
        else:
            cmd[hit] = arg
    return cmd


class Stack:
    """一个可以从网页启停的进程。"""

    def __init__(self, name, spec):
        self.name = name
        self.label = spec.get('label', name)
        self.description = spec.get('description', '')
        self.cmd = list(spec['cmd'])
        self.run_cmd = None         # 最近一次实际执行的命令（加上了预设参数）
        self.preset = None          # 最近一次启动时用的场景预设
        self.origin = None          # 从哪个页面启动的（mapping / navigation / monitor），导航页用它判断小车是否刚出生
        self.before_stop = spec.get('before_stop')
        self.stop_timeout = float(spec.get('stop_timeout', 10))   # s to wait after SIGINT before SIGTERM
        self.stop_on_estop = bool(spec.get('stop_on_estop', False))
        self.page_only = bool(spec.get('page_only', False))   # started only by its page (e.g. bag playback)
        self.env = {str(k): str(v) for k, v in (spec.get('env') or {}).items()}  # extra subprocess environment
        self.proc = None
        self.started_at = None      # 本机时间戳（秒）
        self.generation = 0         # process instance within this console
        # Commands tied to one instance hold this lock through validation and dispatch.
        # Independent stacks need not wait for navigation telemetry or map I/O.
        self.instance_lock = threading.RLock()
        self.exit_code = None
        self.log_path = None
        self.stop_future = None
        self._retired_proc = None
        # 最近一次停止时的结果（例如存图结果），每条是 {'code': ..., 'params': {...}}，由网页翻译成当前语言
        self.messages = []
        # Last stop requested from the console for the current run: {'duration', 'stage', 'exit_code'}.
        # stage 'sigint' is a normal stop (exit codes like -2 or 1 are expected then); 'sigterm' / 'sigkill'
        # mean the process had to be forced.
        self.last_stop = None

    @property
    def stopping(self):
        return self.stop_future is not None

    def group_alive(self):
        proc = self.proc
        if proc is None or self._retired_proc is proc:
            return False
        if proc.poll() is None:
            return True
        # poll() has reaped our session leader. Its PGID stays reserved while
        # children remain; a new process at that PID means it was reused.
        if _group_alive(proc.pid):
            try:
                os.getpgid(proc.pid)
            except ProcessLookupError:
                return True
        self._retired_proc = proc  # Never rediscover this PGID after it disappears.
        return False

    def state(self):
        if self.proc is None:
            return 'idle'
        if self.stopping:
            return 'stopping'
        if self.group_alive():
            return 'running'
        self.exit_code = self.proc.returncode
        return 'exited'

    def info(self):
        st = self.state()
        return {
            'name': self.name, 'label': self.label, 'description': self.description,
            'cmd': ' '.join(self.run_cmd or self.cmd), 'state': st, 'preset': self.preset, 'origin': self.origin,
            'started_at': self.started_at,
            'uptime': round(time.time() - self.started_at, 1) if st in ('running', 'stopping') else None,
            'exit_code': self.exit_code if st == 'exited' else None,
            'messages': list(self.messages),
            'last_stop': dict(self.last_stop) if self.last_stop else None,
            'page_only': self.page_only,
        }


class StackRunning(Exception):
    """进程已经在运行，不能重复启动。"""

    def __init__(self, name):
        super().__init__(name)
        self.name = name


class StackClosing(Exception):
    """The console is shutting down or restarting; no new stacks may start."""

    def __init__(self, name):
        super().__init__(name)
        self.name = name


class ProcessManager:

    def __init__(self, stacks_cfg, log_dir, node, state_file='.running.json'):
        self._stacks = {n: Stack(n, s) for n, s in stacks_cfg.items()}
        self._log_dir = log_dir
        self._node = node           # 用来调用 before_stop 里的服务
        self._lock = threading.Lock()
        self._closed = False
        self._after_stop = {}       # stack name -> [fn(stack)], run in stop() after the process group is gone
        self._before_start = {}     # stack name -> fn(extra_args, preset) -> extra_args, see on_start()
        self._launch_contexts = {}
        self._exclusive_groups = []
        os.makedirs(log_dir, exist_ok=True)
        self._state_path = os.path.join(log_dir, state_file)
        self._unreaped = {}  # Previous console's groups still alive after cleanup.

    def close(self):
        """Reject new stack starts while the console is shutting down or restarting."""
        with self._lock:
            self._closed = True

    def on_stopped(self, name, fn):
        """Call fn(stack) after a console-initiated stop of `name` has finished (e.g. collect GLIM's dump)."""
        self._after_stop.setdefault(name, []).append(fn)

    def on_start(self, name, fn):
        """Call fn(extra_args, preset) -> extra_args before every start of `name`, whoever starts it (a page,
        a batch): e.g. write the SLAM's parameter file and point the command at it. An exception aborts the
        start."""
        self._before_start[name] = fn

    def on_launch(self, name, context):
        """实例通过互斥检查后进入上下文；启动失败时回滚，成功后在实例锁内提交。"""
        self._launch_contexts[name] = context

    def get(self, name):
        return self._stacks.get(name)

    def set_exclusive(self, names):
        """Stacks sharing a resource: checking the group and starting must hold the same lock."""
        group = frozenset(names) & self._stacks.keys()
        with self._lock:
            if group and group not in self._exclusive_groups:
                self._exclusive_groups.append(group)

    def status(self):
        with self._lock:
            return [s.info() for s in self._stacks.values()]

    # ---------------- 启动 ----------------

    def _busy(self, name):
        if name in self._unreaped:
            rec = self._unreaped[name]
            pgid = int(rec['pgid'])
            if _group_alive(pgid) and _is_our_group(pgid, rec['cmd']):
                return True
            del self._unreaped[name]
        return self._stacks[name].state() in ('running', 'stopping')

    def start(self, name, extra_args=None, preset=None, origin=None, *, before_launch=None):
        s = self._stacks[name]
        with s.instance_lock, ExitStack() as launch, self._lock:
            if self._closed:
                raise StackClosing(name)
            if self._busy(name):
                raise StackRunning(name)
            for group in self._exclusive_groups:
                if name in group:
                    for other in sorted(group - {name}):
                        if self._busy(other):
                            raise StackRunning(other)
            if name in self._before_start:
                extra_args = self._before_start[name](list(extra_args or []), preset)
            if name in self._launch_contexts:
                extra_args = launch.enter_context(self._launch_contexts[name](s, list(extra_args or [])))
            stamp = time.strftime('%Y%m%d_%H%M%S')
            log_path = os.path.join(self._log_dir, f'{name}_{stamp}.log')
            env = dict(os.environ, RCUTILS_COLORIZED_OUTPUT='0', PYTHONUNBUFFERED='1', **s.env)
            cmd = merge_args(s.cmd, extra_args)
            if before_launch is not None:
                before_launch()
            s.log_path = log_path
            with open(s.log_path, 'wb') as log:
                s.proc = subprocess.Popen(
                    cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                    start_new_session=True, env=env)
            s.run_cmd = cmd
            s.preset = preset
            s.origin = origin
            s.started_at = time.time()
            s.generation += 1
            s.exit_code = None
            s.last_stop = None
            s.messages = []
            self._save_state()
        return s.info()

    # ---------------- 停止 ----------------

    def request_stop(self, name, *, expected_generation=None):
        """Register a stop now and return its status snapshot without waiting for shutdown."""
        info, _ = self._begin_stop(name, expected_generation)
        return info

    def stop(self, name, *, expected_generation=None):
        """Wait for this generation's stop, including one already requested by the UI."""
        info, done = self._begin_stop(name, expected_generation)
        return done.result() if done is not None else info

    def _begin_stop(self, name, expected_generation=None):
        s = self._stacks[name]
        generation = s.generation if expected_generation is None else expected_generation
        with s.instance_lock, self._lock:
            if s.generation != generation:
                return s.info(), None
            if s.state() != 'running':
                return s.info(), s.stop_future
            # Pin this generation until the worker publishes its result. Starting
            # another instance is forbidden even if the leader exits meanwhile.
            done = s.stop_future = Future()
            try:
                threading.Thread(target=self._stop_group, args=(s, s.proc, done), daemon=True).start()
            except Exception:
                s.stop_future = None
                raise
            return s.info(), done

    def _stop_group(self, s, proc, done):
        msgs = []
        t0 = time.monotonic()
        result = {'stage': None}
        try:
            try:
                self._terminate(s, proc, msgs, result)
            finally:
                with self._lock:
                    s.stop_future = None
                    s.messages = msgs
                    s.last_stop = {'duration': round(time.monotonic() - t0, 2), 'stage': result['stage'],
                                   'exit_code': proc.poll(), 'at': time.time()}
                    self._save_state()
                    info = s.info()
        except Exception as e:
            done.set_exception(e)
            self._node.get_logger().warn(f'{s.name}: stop failed: {e}')
        else:
            done.set_result(info)

    def _terminate(self, s, proc, msgs, result):
        # 1. 停止前的服务调用（例如存地图）
        if s.before_stop:
            try:
                msgs.append(self._node.call_trigger(
                    s.before_stop['service'], float(s.before_stop.get('timeout', 15))))
            except Exception as e:
                msgs.append({'code': 'service_failed', 'params': {
                    'service': s.before_stop.get('service', ''), 'text': str(e)}})

        # 2. SIGINT → SIGTERM → SIGKILL，每一步都发给整个进程组
        msgs += _signal_group(proc.pid, lambda: not s.group_alive(), result, s.stop_timeout)
        try:
            proc.wait(timeout=_REAP_WAIT)
        except subprocess.TimeoutExpired:
            pass
        if s.group_alive():
            msgs.append({'code': 'not_exited', 'params': {}})
            self._node.get_logger().warn(f'{s.name}: process group {proc.pid} did not exit')
            return
        for fn in self._after_stop.get(s.name, []):
            try:
                m = fn(s)
                if m:
                    msgs.append(m)
            except Exception as e:      # a failing hook must not leave the stack in 'stopping'
                msgs.append({'code': 'after_stop_failed', 'params': {'reason': repr(e)}})

    def stop_all(self):
        """控制台退出时停掉所有还在运行的进程。"""
        pending = []
        for name, s in self._stacks.items():
            _, done = self._begin_stop(name)
            if done is not None:
                # Service discovery + call, SIGINT (90 s for GLIM), TERM, KILL,
                # wait() and slack for post-stop hooks. All workers run in parallel.
                service = 2 + float(s.before_stop.get('timeout', 15)) if s.before_stop else 0
                budget = service + s.stop_timeout + _TERM_WAIT + _KILL_WAIT + _REAP_WAIT + _HOOK_GRACE
                pending.append((s, done, time.monotonic() + budget))
        for s, done, deadline in pending:
            try:
                done.result(timeout=max(0, deadline - time.monotonic()))
            except TimeoutError:
                self._node.get_logger().warn(f'{s.name}: timed out waiting for stop; check {self._state_path}')
            except Exception as e:
                self._node.get_logger().warn(f'{s.name}: stop failed: {e}')

    # ---------------- 残留进程 ----------------

    def _save_state(self):
        """把正在运行的进程组写进状态文件（调用者持有锁）。"""
        data = dict(self._unreaped)
        data.update({n: {'pgid': s.proc.pid, 'cmd': s.run_cmd, 'started_at': s.started_at}
                     for n, s in self._stacks.items() if s.group_alive()})
        tmp = self._state_path + '.tmp'
        try:
            with open(tmp, 'w', encoding='utf-8') as f:
                json.dump(data, f)
            os.replace(tmp, self._state_path)
        except OSError as e:
            self._node.get_logger().warn(f'写不了 {self._state_path}：{e}')

    def cleanup_orphans(self):
        """停掉上次控制台留在后台的进程（按状态文件记录，只动自己启动过的进程组）。返回停掉的进程名。"""
        try:
            with open(self._state_path, encoding='utf-8') as f:
                old = json.load(f)
        except (OSError, ValueError):
            return []
        log = self._node.get_logger()
        cleaned = []
        for name, rec in old.items():
            pgid, cmd = int(rec['pgid']), rec.get('cmd') or []
            if not _group_alive(pgid) or not cmd or not _is_our_group(pgid, cmd):
                continue
            log.warn(f'发现上次没有退出的进程 {name}（进程组 {pgid}），正在停止……')
            def finished():
                return not _group_alive(pgid) or not _is_our_group(pgid, cmd)

            _signal_group(pgid, finished)
            if not _group_alive(pgid):
                cleaned.append(name)
            elif _is_our_group(pgid, cmd):
                self._unreaped[name] = rec
                log.warn(f'{name}: process group {pgid} did not exit; retaining recovery record')
        with self._lock:
            self._save_state()
        return cleaned

    def estop_names(self):
        # 与 Popen 和代次登记同步，确保停止快照不会漏掉已通过最后检查的启动。
        with self._lock:
            return [n for n, s in self._stacks.items() if s.stop_on_estop and s.state() == 'running']

    # ---------------- 日志 ----------------

    def log_tail(self, name, lines=200):
        s = self._stacks[name]
        if not s.log_path or not os.path.exists(s.log_path):
            return ''
        # Read backwards until enough complete lines are available. The UI may poll this
        # endpoint repeatedly while SLAM writes a multi-GB log.
        chunks = []
        with open(s.log_path, 'rb') as f:
            pos = f.seek(0, os.SEEK_END)
            newlines = 0
            while pos and newlines <= lines:
                size = min(pos, 16384)
                pos -= size
                f.seek(pos)
                chunk = f.read(size)
                chunks.append(chunk)
                newlines += chunk.count(b'\n')
        text = b''.join(reversed(chunks)).decode('utf-8', errors='replace')
        return ''.join(text.splitlines(keepends=True)[-lines:])

    def log_end(self, name, nbytes=16384):
        """日志最后 nbytes 字节（不读整个文件，适合每秒调用几次）。"""
        s = self._stacks.get(name)
        if s is None or not s.log_path:
            return ''
        try:
            with open(s.log_path, 'rb') as f:
                f.seek(max(0, os.path.getsize(s.log_path) - nbytes))
                return f.read().decode('utf-8', errors='replace')
        except OSError:
            return ''

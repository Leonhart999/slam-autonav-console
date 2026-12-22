"""Recover abandoned local desktop ROS sessions without name-based pkill.

Only same-user/domain/project processes with a dead recorded owner qualify.
The narrow legacy exception is this project's orphaned standalone AMCL binary.
PID file descriptors prevent PID reuse from redirecting a termination signal.
"""
from dataclasses import dataclass
import os
from pathlib import Path
import signal
import time


@dataclass(frozen=True)
class Process:
    pid: int
    ppid: int
    session: int
    started: str
    uid: int
    state: str
    executable: str
    args: tuple
    env: dict


def read_process(pid, proc=Path('/proc')):
    try:
        directory = proc / str(pid)
        if directory.stat().st_uid != os.getuid(): return None
        stat = (directory / 'stat').read_text().rsplit(')', 1)[1].split()
        env = dict(item.split('=', 1) for item in (directory / 'environ').read_bytes().decode(errors='replace').split('\0') if '=' in item)
        return Process(int(pid), int(stat[1]), int(stat[3]), stat[19], directory.stat().st_uid,
                       stat[0], os.readlink(directory / 'exe'),
                       tuple(v for v in (directory / 'cmdline').read_bytes().decode(errors='replace').split('\0') if v), env)
    except (OSError, ValueError, IndexError):
        return None


def service_environment(root, name):
    env = dict(os.environ)
    for key in ('FANMAO_ROS_ROOT', 'FANMAO_ROS_SERVICE', 'FANMAO_ROS_OWNER'):
        env.pop(key, None)
    if name in ('mapping', 'localization', 'navigation'):
        owner = read_process(os.getpid())
        if owner is None: raise RuntimeError('无法记录导航进程归属，请检查 /proc 访问权限')
        env.update(FANMAO_ROS_ROOT=str(Path(root).resolve()), FANMAO_ROS_SERVICE=name,
                   FANMAO_ROS_OWNER=f'{owner.pid}:{owner.started}')
    return env


def is_abandoned(process, processes, root, domain, uid):
    if process.uid != uid or process.state in ('Z', 'X') or process.pid <= 1: return False
    if process.env.get('ROS_DOMAIN_ID', '0') != str(domain): return False
    root = str(Path(root).resolve())
    marker = process.env.get('FANMAO_ROS_OWNER')
    if marker:
        if process.env.get('FANMAO_ROS_ROOT') != root: return False
        if process.env.get('FANMAO_ROS_SERVICE') not in ('mapping', 'localization', 'navigation'): return False
        try: owner_pid, started = marker.split(':'); owner_pid = int(owner_pid)
        except (ValueError, TypeError): return False
        if owner_pid <= 1 or not started.isdigit(): return False
        owner = processes.get(owner_pid)
        # An unreadable live owner is not proof of abandonment.
        if owner is None and Path(f'/proc/{owner_pid}').exists(): return False
        return owner is None or owner.started != started or owner.state in ('Z', 'X')

    # Older releases have no ownership marker. Only recognize the exact AMCL
    # executable + project config + dead launch session + reparented process.
    if process.executable != '/opt/ros/humble/lib/nav2_amcl/amcl': return False
    if process.args[1:] != ('--ros-args', '-r', '__node:=amcl', '--params-file',
                           root + '/config/fishbot-localization.yaml'): return False
    if process.session <= 1 or process.session == process.pid: return False
    if process.session in processes or Path(f'/proc/{process.session}').exists(): return False
    parent = processes.get(process.ppid)
    return process.ppid == 1 or (parent is not None and
        Path(parent.executable).name == 'systemd' and '--user' in parent.args)


def abandoned_processes(root, domain):
    processes = {}
    for directory in Path('/proc').iterdir():
        if directory.name.isdigit():
            value = read_process(int(directory.name))
            if value is not None: processes[value.pid] = value
    return [p for p in processes.values() if is_abandoned(p, processes, root, domain, os.getuid())]


def recover_abandoned(root, domain, cancelled=None):
    cancelled = cancelled or (lambda: False)
    candidates = abandoned_processes(root, domain)
    if not candidates or cancelled(): return []
    handles = []
    try:
        for candidate in candidates:
            if cancelled(): return []
            try:
                fd = os.pidfd_open(candidate.pid)
            except ProcessLookupError:
                continue
            current = read_process(candidate.pid)
            if current is None or current.started != candidate.started:
                os.close(fd)
                continue
            handles.append((candidate, fd))
        for sig, timeout in ((signal.SIGINT, 3), (signal.SIGTERM, 2), (signal.SIGKILL, 1)):
            if cancelled(): return []
            # Recheck ownership before each signal; never signal a process group.
            eligible = {(p.pid, p.started) for p in abandoned_processes(root, domain)}
            for process, fd in handles:
                if (process.pid, process.started) not in eligible: continue
                try: signal.pidfd_send_signal(fd, sig)
                except ProcessLookupError: pass
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                if cancelled(): return []
                if not any((p := read_process(old.pid)) and p.started == old.started and p.state not in ('Z', 'X') for old, _ in handles):
                    return [f'{Path(p.executable).name} (PID {p.pid})' for p, _ in handles]
                time.sleep(.05)
        remaining = [str(old.pid) for old, _ in handles if (p := read_process(old.pid)) and p.started == old.started and p.state not in ('Z', 'X')]
        if remaining: raise RuntimeError('遗留进程未能退出，PID：' + ', '.join(remaining))
        return [f'{Path(p.executable).name} (PID {p.pid})' for p, _ in handles]
    finally:
        for _, fd in handles: os.close(fd)

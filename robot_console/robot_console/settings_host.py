"""主机信息和限时磁盘统计，只读取运行中的路径。"""
import os
import platform
import shutil
import stat
import time
from concurrent.futures import wait

from . import open_folder
from .display_paths import shown
from .version import REPO, VERSION


def folder_info(key, path, *, clock=time.monotonic):
    base = {'key': key, 'path': shown(path), 'exists': False, 'bytes': 0, 'items': 0, 'partial': False}
    deadline = clock() + 2
    try:
        mode = os.lstat(path).st_mode
    except (FileNotFoundError, NotADirectoryError):
        return base
    except OSError:
        return dict(base, partial=True)
    if not stat.S_ISDIR(mode):
        return base
    base['exists'] = True
    pending = [path]
    while pending:
        if clock() >= deadline:
            return dict(base, partial=True)
        directory = pending.pop()
        try:
            with os.scandir(directory) as entries:
                for entry in entries:
                    if clock() >= deadline:
                        return dict(base, partial=True)
                    if directory == path and not entry.name.startswith('.'):
                        base['items'] += 1
                    try:
                        if entry.is_dir(follow_symlinks=False):
                            pending.append(entry.path)
                        elif entry.is_file(follow_symlinks=False):
                            base['bytes'] += entry.stat(follow_symlinks=False).st_size
                    except OSError:
                        base['partial'] = True
        except OSError:
            base['partial'] = True
    return base


def disk_info(paths):
    disks, devices = [], set()
    for path in paths:
        try:
            device = os.stat(path).st_dev
            if device not in devices:
                usage = shutil.disk_usage(path)
                disks.append(dict(path=shown(path), total=usage.total, used=usage.used, free=usage.free))
                devices.add(device)
        except OSError:
            continue
    return disks


def storage(cfg, pool, *, scan=folder_info):
    root = cfg['paths']['data_root']
    folders = [('data_root', root), ('maps', cfg['mapping']['maps_dir']), ('runs', cfg['mapping']['runs_dir']),
               *(('bags', path) for path in cfg['playback']['bag_dirs']),
               ('results', cfg['evaluation']['results_dir']), ('logs', cfg['server']['log_dir'])]
    disks = pool.submit(disk_info, [root, *cfg['playback'].get('space_check', [])])
    walks = [pool.submit(scan, key, path) for key, path in folders]
    done, pending = wait([disks, *walks], timeout=5.5)
    for job in pending:
        job.cancel()
    # A blocked filesystem call can outlive the scan budget. Do not join its worker here.
    results = [job.result() if job in done else dict(key=key, path=shown(path), exists=False,
                                                     items=0, bytes=0, partial=True)
               for job, (key, path) in zip(walks, folders)]
    return {'folders': results, 'disks': disks.result() if disks in done else []}


def about(cfg, plugins):
    try:
        entries = plugins.list()
        if isinstance(entries, dict):
            entries = entries['plugins']
        enabled, total = sum(p.get('enabled') is True for p in entries), len(entries)
    except Exception:
        enabled = total = None
    try:
        os_name = platform.freedesktop_os_release()['PRETTY_NAME']
    except (OSError, KeyError):
        os_name = platform.system()
    evo = cfg['evaluation']['evo_python']
    target = cfg.get('user_config_target')
    return {
        'version': VERSION, 'repo': REPO, 'ros_distro': os.getenv('ROS_DISTRO', ''),
        'rmw': os.getenv('RMW_IMPLEMENTATION') or 'rmw_fastrtps_cpp',
        'domain_id': os.getenv('ROS_DOMAIN_ID') or '0', 'python': platform.python_version(),
        'os': os_name, 'wsl': open_folder.is_wsl(), 'kernel': platform.release(),
        'venv': shown(cfg['server']['venv']), 'evo_python': shown(evo),
        'evo_ok': os.path.isfile(evo) and os.access(evo, os.X_OK),
        'plugins_enabled': enabled, 'plugins_total': total,
        'config_files': [shown(str(p)) for p in cfg['config_files']],
        'user_file': shown(str(target)) if target else None, 'host': cfg['server']['host'],
        'port': cfg['server']['port'], 'data_root': shown(cfg['paths']['data_root']),
    }

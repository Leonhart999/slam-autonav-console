"""Locate immutable runtime resources in a checkout or a colcon installation."""
import os
from pathlib import Path


def runtime_root():
    override = os.environ.get('FANMAO_RUNTIME_ROOT')
    if override:
        root = Path(override).resolve()
        if not (root / 'config').is_dir() or not (root / 'scripts').is_dir():
            raise RuntimeError('FANMAO_RUNTIME_ROOT 缺少 config 或 scripts')
        return root
    module = Path(__file__).resolve()
    if (module.parents[1] / 'package.xml').is_file():
        return module.parents[4]
    from ament_index_python.packages import get_package_share_directory
    return Path(get_package_share_directory('fanmao_bringup')) / 'runtime'


def camera_socket():
    base = Path(os.environ.get('XDG_RUNTIME_DIR', f'/tmp/fanmao-{os.getuid()}')) / 'fanmao'
    return Path(os.environ.get('FANMAO_CAMERA_SOCKET', str(base / f"camera-{os.environ.get('ROS_DOMAIN_ID', '0')}.sock")))


def resource_path(relative):
    checkout = Path(__file__).resolve().parents[1]
    if (checkout / 'package.xml').is_file():
        return checkout / relative
    from ament_index_python.packages import get_package_share_directory
    return Path(get_package_share_directory('fanmao_bringup')) / relative

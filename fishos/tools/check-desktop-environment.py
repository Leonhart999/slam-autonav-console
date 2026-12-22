#!/usr/bin/python3
"""Read-only desktop prerequisites; never starts nodes or invokes sudo/apt."""
import concurrent.futures
import json
import os
from pathlib import Path
import platform
import subprocess
import shutil

ROOT = Path(__file__).resolve().parent.parent

def probe(script, *args):
    env = dict(os.environ)
    for key in ('AMENT_PREFIX_PATH', 'CMAKE_PREFIX_PATH', 'COLCON_PREFIX_PATH',
                'PYTHONPATH', 'LD_LIBRARY_PATH', 'ROS_DISTRO', 'ROS_VERSION',
                'CONDA_PREFIX', 'VIRTUAL_ENV'):
        env.pop(key, None)
    env['PATH'] = '/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin'
    try:
        result = subprocess.run(['/bin/bash', '-c', script, 'environment-check', *map(str, args)],
                                env=env, capture_output=True, text=True, timeout=25)
        return result.returncode == 0, (result.stdout + result.stderr).strip()[-1800:]
    except (OSError, subprocess.TimeoutExpired) as error:
        return False, str(error)


def check():
    release = {}
    for line in Path('/etc/os-release').read_text().splitlines():
        if '=' in line:
            key, value = line.split('=', 1)
            release[key] = value.strip('"')
    supported = release.get('ID') == 'ubuntu' and release.get('VERSION_ID') == '22.04' and platform.machine() in ('x86_64', 'aarch64')
    ws = Path(os.environ.get('FISHBOT_DESKTOP_WS', str(Path.home() / 'fishbot_ws')))
    lidar = Path(os.environ.get('FISHBOT_LIDAR_WS', str(Path.home() / 'fishbot_lidar_ws')))
    nav = Path(os.environ.get('FISHBOT_NAV_WS', str(Path.home() / 'fishbot_nav')))
    cart = Path(os.environ.get('FISHBOT_CARTOGRAPHER_RUNTIME', str(Path.home() / 'fishbot_cartographer_runtime')))
    ros = 'source /opt/ros/humble/setup.bash && '
    libraries = "libs=$(ldd \"$exe\") || exit 1; if [[ $libs == *'not found'* ]]; then printf '%s\\n' \"$libs\"; exit 1; fi; printf '%s\\n' \"$exe\""
    specs = [
        ('system', '系统工具与 Python', 'system', "for c in ffmpeg ffprobe git curl cmake g++ colcon rosdep ip ping sudo x-terminal-emulator; do command -v \"$c\" || exit 1; done; /usr/bin/python3 -c 'import PIL, yaml, numpy'", []),
        ('ros', 'ROS 2 Humble / rclpy', 'ros', ros + "[[ $ROS_DISTRO == humble ]] && /usr/bin/python3 -c 'import rclpy' && ros2 pkg prefix rviz2", []),
        ('nav', 'Nav2 导航与控制器', 'nav', ros + 'for p in ros2bag rosbag2_py rosbag2_storage_default_plugins nav2_bringup nav2_amcl nav2_navfn_planner nav2_regulated_pure_pursuit_controller; do ros2 pkg prefix "$p" || exit 1; done', []),
        ('agent', '底盘 micro-ROS Agent', 'agent', 'source "$1/bin/env.sh" || exit 1; ros2 pkg executables micro_ros_agent | /usr/bin/grep -q micro_ros_agent || exit 1; exe=$(ros2 pkg prefix micro_ros_agent)/lib/micro_ros_agent/micro_ros_agent; ' + libraries, [ws]),
        ('lidar', 'MiniV1 雷达、模型与建图', 'lidar',
         'source /opt/ros/humble/setup.bash || exit 1; source "$1/install/local_setup.bash" || exit 1; source "$2/install/local_setup.bash" || exit 1; '
         'for p in ydlidar fishbot_description fishbot_bringup fishbot_cartographer xacro robot_state_publisher; do ros2 pkg prefix "$p" || exit 1; done; '
         'exe=/opt/ros/humble/lib/cartographer_ros/cartographer_node; '
         'if [[ -d "$3/root/opt/ros/humble" ]]; then exe="$3/root/opt/ros/humble/lib/cartographer_ros/cartographer_node"; export LD_LIBRARY_PATH="$3/root/opt/ros/humble/lib:$3/root/usr/lib/$(dpkg-architecture -qDEB_HOST_MULTIARCH):${LD_LIBRARY_PATH:-}"; fi; '
         'test -x "$exe" || exit 1; ' + libraries, [lidar, nav, cart]),
        ('interfaces', '客户端自定义 ROS 接口', 'interfaces', 'source "$1/tools/runtime-env.sh"', [ROOT]),
    ]
    def item(spec):
        key, label, action, script, args = spec
        ok, detail = probe(script, *args)
        return dict(id=key, label=label, status='ready' if ok else 'missing', action=action, detail=detail or ('检查通过' if ok else '检查未通过'))
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as executor:
        items = list(executor.map(item, specs))
    _, network = probe('ip -br -4 address')
    _, locales = probe('locale -a')
    context = [
        {'label': '网卡 IPv4（板端服务器地址需人工核对）', 'detail': network or '未读取到网卡地址'},
        {'label': 'UTF-8 locale', 'detail': '\n'.join(line for line in locales.splitlines() if 'utf' in line.lower()) or '未检测到 UTF-8 locale，请参考 ROS 安装说明配置'},
        {'label': '用户目录可用空间', 'detail': f'{shutil.disk_usage(Path.home()).free / (1024 ** 3):.1f} GiB；首次源码构建需要预留数 GiB'},
        {'label': '板端与网络配置', 'detail': '底盘使用电脑 UDP 8888，雷达使用电脑 TCP 8889；实际 Agent 端口与 ROS Domain 以设备连接详情及配置文件为准。Wi-Fi、服务器 IP、串口权限和防火墙需人工核对，不会自动改动。'},
    ]
    return dict(context=context, supported=supported, system=f"{release.get('PRETTY_NAME', '未知系统')} · {platform.machine()}", items=items,
                workspace=str(ws), checkedAt=__import__('datetime').datetime.now().isoformat())

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true', help='仍只读；任一依赖未通过时返回失败')
    args = parser.parse_args()
    report = check()
    print(json.dumps(report, ensure_ascii=False))
    if args.verify and (not report['supported'] or any(item['status'] != 'ready' for item in report['items'])):
        raise SystemExit(1)

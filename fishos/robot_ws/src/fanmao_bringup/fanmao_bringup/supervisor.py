"""One desktop-owned runtime; EOF/exit still ends control, no autonomous resume."""
import argparse
import os
import signal
import subprocess
import sys
import time
from fanmao_bringup.paths import camera_socket


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workspace', required=True)
    parser.add_argument('--observe-services', action='store_true')
    args = parser.parse_args()
    try:
        from fanmao_interfaces.srv import CapturePhoto
        from fishbot_interfaces.srv import FishBotConfig
        if not hasattr(FishBotConfig.Request(), 'operation'):
            raise ImportError('FishBotConfig 版本过旧')
    except ImportError as exc:
        raise SystemExit(f'ROS 接口未构建或版本不兼容：{exc}。请运行 bash tools/build-robot.sh')
    # Preserve the pipe protocol: only the bridge writes stdout.
    env = dict(os.environ, RCUTILS_LOGGING_USE_STDOUT='0')
    camera = subprocess.Popen([sys.executable, '-u', '-m', 'fanmao_camera.node'], stdin=subprocess.DEVNULL,
                              stdout=sys.stderr, stderr=sys.stderr, env=env)
    children = [camera]
    stopping = False

    def stop(*_):
        nonlocal stopping
        stopping = True

    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, stop)
    try:
        deadline = time.monotonic()+10
        while not stopping and time.monotonic() < deadline:
            if camera.poll() is not None:
                raise RuntimeError('摄像头服务启动失败')
            # Socket health, not just stale filesystem existence.
            try:
                from fanmao_camera.client import LocalConnection
                connection = LocalConnection(camera_socket(), timeout=.2)
                try:
                    connection.request('GET', '/health')
                    if connection.getresponse().status == 200:
                        break
                finally:
                    connection.close()
            except OSError:
                time.sleep(.05)
        else:
            raise RuntimeError('摄像头服务未就绪')
        command = [sys.executable, '-u', '-m', 'fanmao_device.bridge', '--workspace', args.workspace]
        if args.observe_services:
            command.append('--observe-services')
        bridge = subprocess.Popen(command, stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr, env=env)
        children.append(bridge)
        while not stopping and all(p.poll() is None for p in children):
            time.sleep(.1)
        return bridge.returncode or camera.returncode or 0
    finally:
        # Bridge first: its normal shutdown disables velocity and cancels goals.
        for child in reversed(children):
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    child.kill(); child.wait()


if __name__ == '__main__':
    sys.exit(main())

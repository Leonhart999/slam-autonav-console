"""Test the installed SDK on isolated PTYs without starting ROS or accessing hardware."""
import os
from pathlib import Path
import pty
import struct
import subprocess
import tempfile
import threading
import time
import unittest


class DriverReconnectTest(unittest.TestCase):
    def compile_sdk_test(self, fixture, executable, sanitizer=False):
        flags = ['-fsanitize=address', '-fno-omit-frame-pointer'] if sanitizer else []
        sdk = Path(os.environ.get('FISHBOT_LIDAR_WS', Path.home() / 'fishbot_lidar_ws')) / 'src/ydlidar_ros2/sdk'
        self.assertTrue(sdk.is_dir(), f'Build/install the pinned lidar SDK first: {sdk}')
        sources = sorted((sdk / 'src').glob('*.cpp')) + sorted((sdk / 'src/impl/unix').glob('*.cpp'))
        for source in sorted((sdk / 'src').glob('*.c')):
            obj = Path(executable).parent / (source.stem + '.o')
            build_c = subprocess.run(['gcc', '-g', *flags, '-I', str(sdk / 'include'),
                                      '-I', str(sdk / 'src'), '-c', str(source), '-o', str(obj)],
                                     capture_output=True, text=True, timeout=30)
            self.assertEqual(build_c.returncode, 0, build_c.stdout + build_c.stderr)
            sources.append(obj)
        build = subprocess.run([
            'g++', '-std=c++14', '-g', *flags,
            '-I', str(sdk / 'include'), '-I', str(sdk / 'src'),
            str(fixture), *map(str, sources),
            '-pthread', '-lrt', '-o', str(executable),
        ], capture_output=True, text=True, timeout=90)
        self.assertEqual(build.returncode, 0, build.stdout + build.stderr)

    def test_reconnect_with_heap_allocated_device_path(self):
        with tempfile.TemporaryDirectory(prefix='fishos-reconnect-regression-') as folder:
            executable = Path(folder) / 'reconnect'
            self.compile_sdk_test(Path(__file__).with_suffix('.cpp'), executable, sanitizer=True)
            master, slave = pty.openpty()
            try:
                device = Path(folder) / 'tty_laser'
                device.symlink_to(os.ttyname(slave))
                result = subprocess.run([str(executable), str(device)], capture_output=True,
                                        text=True, timeout=20,
                                        env={**os.environ, 'ASAN_OPTIONS': 'detect_leaks=0'})
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn('Three SDK reconnects succeeded', result.stdout)
            finally:
                os.close(master)
                os.close(slave)

    def test_revolution_clock_and_cached_scan_age(self):
        def packet(start, count):
            kind = 1 if start == 0 else 0
            first = round(start * 360 * 64 / 390) * 2 + 1
            last = round((start + count - 1) * 360 * 64 / 390) * 2 + 1
            distance = 4000
            check = 0x55AA ^ (count << 8 | kind) ^ first ^ last
            if count % 2:
                check ^= distance
            return struct.pack('<HBBHHH', 0x55AA, kind, count, first, last, check) + (
                struct.pack('<H', distance) * count
            )

        ring = packet(0, 1) + packet(1, 195) + packet(196, 194)
        with tempfile.TemporaryDirectory(prefix='fishos-scan-clock-') as folder:
            executable = Path(folder) / 'timing'
            self.compile_sdk_test(Path(__file__).with_name('test_driver_timing.cpp'), executable)
            master, slave = pty.openpty()
            try:
                with subprocess.Popen(
                    [str(executable), os.ttyname(slave)], text=True, bufsize=1,
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                ) as process:
                    fast, hold = threading.Event(), threading.Event()

                    def send_rings():
                        while not hold.is_set():
                            os.write(master, ring)
                            hold.wait(.1 if fast.is_set() else .38)

                    sender = threading.Thread(target=send_rings)
                    sender.start()
                    output = []
                    try:
                        for line in process.stdout:
                            output.append(line.rstrip())
                            if line.strip() == 'FAST':
                                fast.set()
                            elif line.strip() == 'HOLD':
                                hold.set()
                                sender.join()
                                time.sleep(.1)
                                os.write(master, ring)
                            else:
                                continue
                            process.stdin.write('ok\n')
                            process.stdin.flush()
                        self.assertEqual(process.wait(timeout=2), 0, '\n'.join(output))
                    finally:
                        hold.set()
                        sender.join()
                        if process.poll() is None:
                            process.kill()
            finally:
                os.close(master)
                os.close(slave)


if __name__ == '__main__':
    unittest.main()

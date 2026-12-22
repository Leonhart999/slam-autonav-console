#!/usr/bin/env python3
"""Read-only/preflight regression checks; never runs apt or motion commands."""
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class InstallerPreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="fishos-preflight-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.ws = self.base / "workspace"
        self.audit = self.base / "unexpected-side-effects"
        self.spy_bin = self.base / "spy-bin"
        self.spy_bin.mkdir()
        for name in ("sudo", "apt-get", "colcon", "cmake", "rosdep"):
            script = self.spy_bin / name
            script.write_text('#!/bin/bash\nprintf "%s\\n" "$0" >> "$FISHBOT_TEST_AUDIT"\nexit 99\n')
            script.chmod(0o755)
        self.env = os.environ.copy()
        for name in ("ROS_DISTRO", "ROS_VERSION", "CONDA_PREFIX", "VIRTUAL_ENV"):
            self.env.pop(name, None)
        self.env["PATH"] = str(self.spy_bin) + os.pathsep + self.env["PATH"]
        self.env["FISHBOT_TEST_AUDIT"] = str(self.audit)

    def run_installer(self, *args, root=ROOT):
        return subprocess.run(
            ["bash", str(root / "scripts/install-fishbot.sh"),
             "--workspace", str(self.ws), *args],
            env=self.env, text=True, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, timeout=20,
        )

    def assert_no_install(self):
        self.assertFalse(self.audit.exists(), "unexpected sudo/apt/build command")
        self.assertFalse(self.ws.exists(), "unexpected workspace creation")

    def test_missing_ros_aborts_before_installation(self):
        result = self.run_installer("--ros-prefix", str(self.base / "missing-ros"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("未检测到 ROS 2 Humble", result.stdout)
        self.assertIn("安装已终止", result.stdout)
        command = next(line.strip() for line in result.stdout.splitlines()
                       if line.strip().startswith("sudo bash "))
        self.assertEqual(shlex.split(command), ["sudo", "bash",
                         str(ROOT / "scripts/install_ros2_humble.sh"), "--minimal"])
        self.assert_no_install()

    def test_ros_installer_help_has_no_install_side_effects(self):
        result = subprocess.run(
            ["bash", str(ROOT / "scripts/install_ros2_humble.sh"), "--help"],
            env=self.env, text=True, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("scripts/install_ros2_humble.sh", result.stdout)
        self.assertIn("--minimal", result.stdout)
        self.assertIn("--skip-upgrade", result.stdout)
        self.assert_no_install()

    def test_corrupt_bundled_ros_source_aborts_before_sudo_or_apt(self):
        bundle = self.base / "bundle"
        shutil.copytree(ROOT / "scripts", bundle / "scripts")
        shutil.copytree(ROOT / "vendor", bundle / "vendor")
        (bundle / "tools").mkdir()
        shutil.copyfile(ROOT / "tools/vendor-bundle.py", bundle / "tools/vendor-bundle.py")
        for deb in (bundle / "vendor").glob("ros2-apt-source*.deb"):
            deb.write_bytes(b"corrupt package")
        result = subprocess.run(
            ["bash", str(bundle / "scripts/install_ros2_humble.sh"), "--bundled", "--mirror", "official"],
            env=self.env, text=True, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, timeout=10,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("校验失败", result.stdout)
        self.assert_no_install()

    def test_ros1_or_other_ros2_prefix_rejected(self):
        prefix = self.base / "wrong-ros"
        prefix.mkdir()
        for version, distro in (("1", "noetic"), ("2", "jazzy")):
            with self.subTest(distro=distro):
                (prefix / "setup.bash").write_text(
                    f"export ROS_VERSION={version}\nexport ROS_DISTRO={distro}\n")
                result = self.run_installer("--ros-prefix", str(prefix))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("不是 ROS 2 Humble", result.stdout)
                self.assert_no_install()

    @unittest.skipUnless(Path("/opt/ros/humble/setup.bash").exists(), "requires Humble")
    def test_check_succeeds_without_writes(self):
        result = self.run_installer("--check")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("未进行安装", result.stdout)
        self.assert_no_install()

    @unittest.skipUnless(Path("/opt/ros/humble/setup.bash").exists(), "requires Humble")
    def test_invalid_inputs_stop_before_installation(self):
        for option, value in (("--port", "0"), ("--port", "65536"),
                              ("--domain-id", "233"), ("--jobs", "0"),
                              ("--robot-ip", "192.168.123.999")):
            with self.subTest(option=option, value=value):
                result = self.run_installer(option, value)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assert_no_install()

    @unittest.skipUnless(Path("/opt/ros/humble/setup.bash").exists(), "requires Humble")
    def test_corrupt_archive_stops_before_installation(self):
        bundle = self.base / "bundle"
        shutil.copytree(ROOT / "scripts", bundle / "scripts")
        shutil.copytree(ROOT / "vendor", bundle / "vendor")
        with (bundle / "vendor/micro_ros_msgs.tar.gz").open("ab") as stream:
            stream.write(b"broken archive")
        result = self.run_installer(root=bundle)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("校验失败", result.stdout)
        self.assert_no_install()

    @unittest.skipUnless(Path("/opt/ros/humble/setup.bash").exists(), "requires Humble")
    def test_existing_user_workspace_is_preserved(self):
        self.ws.mkdir()
        sentinel = self.ws / "user-file.txt"
        sentinel.write_text("keep my work\n")
        result = self.run_installer()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("不会覆盖", result.stdout)
        self.assertFalse(self.audit.exists())
        self.assertEqual(sentinel.read_text(), "keep my work\n")
        self.assertEqual(list(self.ws.iterdir()), [sentinel])


if __name__ == "__main__":
    unittest.main(verbosity=2)

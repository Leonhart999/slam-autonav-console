#!/usr/bin/python3
"""Offline bundled-resource regressions. No APT, sudo, nodes or motion."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("vendor_bundle", ROOT / "tools/vendor-bundle.py")
bundle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bundle)


class VendorTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="fanmao-bundle-test-")
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)

    def test_every_asset_matches_lock_and_source_versions(self):
        entries = json.loads((ROOT / "vendor/sources.lock.json").read_text())["sources"]
        for entry in entries:
            with self.subTest(name=entry["name"]):
                _, archive = bundle.resource(entry["name"])
                self.assertTrue(archive.is_file())
        self.assertEqual(len(entries), 8)

    def test_driver_extraction_and_repeated_patches_need_no_git_fetch(self):
        driver = self.directory / "驱动 workspace"
        bundle.extract("ydlidar_ros2", driver)
        for name in ("ydlidar-humble-miniv1.patch", "ydlidar-reconnect-path.patch",
                     "ydlidar-scan-timing.patch"):
            patch = ROOT / "dependencies/patches" / name
            subprocess.run(["git", "-C", str(driver), "apply", "--check", str(patch)], check=True)
            subprocess.run(["git", "-C", str(driver), "apply", str(patch)], check=True)
            subprocess.run(["git", "-C", str(driver), "apply", "--reverse", "--check", str(patch)], check=True)
        (driver / "user-file").write_text("preserve")
        bundle.extract("ydlidar_ros2", driver)
        self.assertEqual((driver / "user-file").read_text(), "preserve")
        model = self.directory / "model"
        bundle.extract("fishbot_nav", model)
        self.assertTrue((model / "src/fishbot_description/package.xml").is_file())

    def test_unknown_directory_and_corrupt_archive_are_preserved_and_rejected(self):
        target = self.directory / "user-source"
        target.mkdir()
        (target / "keep").write_text("original")
        with self.assertRaisesRegex(ValueError, "未修改"):
            bundle.extract("fishbot_nav", target)
        self.assertEqual((target / "keep").read_text(), "original")
        vendor = self.directory / "vendor"
        vendor.mkdir()
        (vendor / "sources.lock.json").write_bytes((ROOT / "vendor/sources.lock.json").read_bytes())
        (vendor / "fishbot_nav.tar.gz").write_bytes(b"corrupt")
        with mock.patch.object(bundle, "ROOT", self.directory):
            with self.assertRaisesRegex(ValueError, "校验失败"):
                bundle.extract("fishbot_nav", self.directory / "new-source")
        self.assertFalse((self.directory / "new-source").exists())

    def test_rosdep_update_and_resolve_work_with_network_disabled(self):
        cache = self.directory / "rosdep 本地"
        bundle.prepare_rosdep(cache)
        env = {
            **os.environ,
            "ROSDEP_SOURCE_PATH": str(cache / "sources.list.d"),
            "ROSDISTRO_INDEX_URL": (cache / "index-v4.yaml").as_uri(),
            "ROS_HOME": str(cache / "ros-home"),
        }
        # File URLs remain allowed; any attempted network connection raises.
        script = """
import socket, sys
def deny(*args, **kwargs):
    raise AssertionError('Installer attempted a network request')
socket.socket.connect = deny
socket.create_connection = deny
from rosdep2.main import rosdep_main
sys.exit(rosdep_main(sys.argv[1:]))
"""
        for args in (
            ["update", "--rosdistro", "humble"],
            ["resolve", "--rosdistro", "humble", "--os", "ubuntu:jammy", "asio", "rclcpp"],
        ):
            result = subprocess.run(
                ["/usr/bin/python3", "-c", script, *args],
                env=env, capture_output=True, text=True, timeout=40,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("ERROR:", result.stderr)
        self.assertIn("ros-humble-rclcpp", result.stdout)
        self.assertIn("libasio-dev", result.stdout)

    def test_agent_identity_ignores_new_vendor_assets(self):
        import hashlib
        lines = (ROOT / "vendor/SHA256SUMS").read_bytes().splitlines(keepends=True)
        original = b"".join(lines[:4])
        command = "awk '$2 == \"micro_ros_setup.tar.gz\" || $2 == \"micro-ROS-Agent.tar.gz\" || $2 == \"micro_ros_msgs.tar.gz\" || $2 == \"Micro-XRCE-DDS-Agent.tar.gz\"' vendor/SHA256SUMS | sha256sum"
        actual = subprocess.check_output(["bash", "-c", command], cwd=ROOT, text=True).split()[0]
        self.assertEqual(actual, hashlib.sha256(original).hexdigest())


if __name__ == "__main__":
    unittest.main(verbosity=2)

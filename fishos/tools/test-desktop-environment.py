#!/usr/bin/python3
"""Read-only environment regressions; never install packages or start ROS nodes.

Run with /usr/bin/python3 tools/test-desktop-environment.py. Host ROS is optional;
the Cartographer regression also exercises a real existing runtime when present.
"""
import importlib.util
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parent.parent


def load_checker(root=ROOT):
    spec = importlib.util.spec_from_file_location(
        "desktop_environment_checker", root / "tools/check-desktop-environment.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def items_by_id(report):
    return {item["id"]: item for item in report["items"]}


class DesktopEnvironmentTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="fanmao-env-regression-")
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        self.checker = load_checker()

    def missing_workspaces(self):
        return {
            "FISHBOT_DESKTOP_WS": str(self.directory / "missing-agent"),
            "FISHBOT_LIDAR_WS": str(self.directory / "missing-lidar"),
            "FISHBOT_NAV_WS": str(self.directory / "missing-model"),
        }

    def test_missing_agent_is_reported_without_creating_workspace(self):
        workspace = self.directory / "missing-agent"
        with mock.patch.dict(os.environ, {"FISHBOT_DESKTOP_WS": str(workspace)}):
            report = self.checker.check()
        self.assertEqual(items_by_id(report)["agent"]["status"], "missing")
        self.assertEqual(report["workspace"], str(workspace))
        self.assertFalse(workspace.exists())

    def test_missing_driver_and_model_cannot_pass_with_existing_cartographer(self):
        cartographer = Path(
            os.environ.get(
                "FISHBOT_CARTOGRAPHER_RUNTIME",
                str(Path.home() / "fishbot_cartographer_runtime"),
            )
        )
        executable = (
            cartographer
            / "root/opt/ros/humble/lib/cartographer_ros/cartographer_node"
        )
        if not executable.is_file():
            self.skipTest("Host has no existing user Cartographer runtime")
        variables = self.missing_workspaces()
        variables["FISHBOT_CARTOGRAPHER_RUNTIME"] = str(cartographer)
        with mock.patch.dict(os.environ, variables):
            report = self.checker.check()
        self.assertEqual(
            items_by_id(report)["lidar"]["status"],
            "missing",
            "A valid Cartographer runtime must not hide missing driver/model overlays",
        )
        for path in variables.values():
            if str(self.directory) in path:
                self.assertFalse(Path(path).exists())

    def test_missing_ros_fails_all_ros_checks_without_installing_or_starting_nodes(self):
        # Intercept the bash source builtin, so the real probes run against a
        # missing ROS installation without touching /opt/ros on this machine.
        # This applies inside Agent and runtime-env setup scripts as well.
        deny_ros = """
source() {
    if [[ "$1" == /opt/ros/humble/setup.bash ]]; then
        echo 'simulated missing ROS 2 Humble' >&2
        return 1
    fi
    builtin source "$@"
}
"""
        agent = self.directory / "agent"
        (agent / "bin").mkdir(parents=True)
        (agent / "bin/env.sh").write_text(
            "source /opt/ros/humble/setup.bash || return 1\n"
        )
        variables = self.missing_workspaces()
        variables["FISHBOT_DESKTOP_WS"] = str(agent)
        variables["FANMAO_INTERFACE_INSTALL"] = str(self.directory / "interfaces")
        real_run = subprocess.run
        commands = []

        def intercept(argv, *args, **kwargs):
            commands.append(list(argv))
            self.assertEqual(argv[:2], ["/bin/bash", "-c"])
            argv = [*argv[:2], deny_ros + argv[2], *argv[3:]]
            return real_run(argv, *args, **kwargs)

        with mock.patch.dict(os.environ, variables), mock.patch.object(
            self.checker.subprocess, "run", side_effect=intercept
        ):
            report = self.checker.check()
        items = items_by_id(report)
        for key in ("ros", "nav", "agent", "lidar", "interfaces"):
            with self.subTest(item=key):
                self.assertEqual(items[key]["status"], "missing")
        self.assertGreaterEqual(len(commands), 6)
        forbidden = re.compile(
            r"(?:^|[;&\n]|\bexec\s+)\s*(?:sudo\b|apt(?:-get)?\b|colcon\b|"
            r"ros2\s+(?:run|launch|daemon|node|topic)\b)",
            re.MULTILINE,
        )
        for argv in commands:
            self.assertIsNone(forbidden.search(argv[2]), argv[2])
            self.assertNotIn("rclpy.init(", argv[2])
        self.assertFalse(Path(variables["FISHBOT_LIDAR_WS"]).exists())
        self.assertFalse(Path(variables["FISHBOT_NAV_WS"]).exists())
        self.assertFalse(Path(variables["FANMAO_INTERFACE_INSTALL"]).exists())

    def test_source_checker_rejects_missing_explicit_interface_install(self):
        interfaces = self.directory / "missing-source-interfaces"
        with mock.patch.dict(
            os.environ, {"FANMAO_INTERFACE_INSTALL": str(interfaces)}
        ):
            report = self.checker.check()
        self.assertEqual(items_by_id(report)["interfaces"]["status"], "missing")
        self.assertFalse(interfaces.exists())

    def test_packaged_resources_do_not_borrow_source_checkout_interfaces(self):
        # Preserve the actual resource layout, but deliberately omit developer
        # build/install outputs exactly as electron-builder extraResources does.
        runtime = self.directory / "opt/fanmao/resources/runtime"
        for relative in (
            "tools/check-desktop-environment.py",
            "tools/runtime-env.sh",
            "tools/check-interfaces.py",
            "dependencies/interfaces.lock.json",
        ):
            target = runtime / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / relative, target)
        for package in ("fishbot_interfaces", "fanmao_interfaces"):
            shutil.copytree(
                ROOT / "robot_ws/src" / package,
                runtime / "robot_ws/src" / package,
                ignore=shutil.ignore_patterns("__pycache__", "*.egg-info"),
            )
        installed = ROOT / "robot_ws/install"
        variables = self.missing_workspaces()
        variables.update(
            {
                "XDG_DATA_HOME": str(self.directory / "fresh-user-data"),
                # Simulate a desktop launched from a developer shell with an
                # unrelated generated interface overlay already in its env.
                "AMENT_PREFIX_PATH": str(installed),
                "CMAKE_PREFIX_PATH": str(installed),
                "COLCON_PREFIX_PATH": str(installed),
                "PYTHONPATH": str(installed),
            }
        )
        checker = load_checker(runtime)
        with mock.patch.dict(os.environ, variables):
            os.environ.pop("FANMAO_INTERFACE_INSTALL", None)
            report = checker.check()
        self.assertEqual(checker.ROOT, runtime)
        self.assertEqual(items_by_id(report)["interfaces"]["status"], "missing")
        self.assertFalse((runtime / "robot_ws/install").exists())
        self.assertFalse(Path(variables["XDG_DATA_HOME"]).exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)

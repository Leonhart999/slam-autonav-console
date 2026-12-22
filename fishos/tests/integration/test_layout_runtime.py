import importlib
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import yaml

ROOT = Path(__file__).resolve().parents[2]


class LayoutTests(TestCase):
    def test_importing_preflight_never_initializes_ros(self):
        with patch('rclpy.init') as init:
            module = importlib.import_module('fanmao_navigation.preflight')
            importlib.reload(module)
        init.assert_not_called()

    def test_dependency_pins_and_canonical_compatibility_links(self):
        pins = yaml.safe_load((ROOT/'dependencies/sources.repos').read_text())['repositories']
        script = (ROOT/'scripts/install-lidar-native.sh').read_text()
        for name in ('ydlidar_ros2','fishbot_nav'):
            self.assertIn(pins[name]['version'],script)
        for alias, canonical in [
            ('config','robot_ws/src/fanmao_bringup/config'),
            ('desktop_app/ros/fishbot_interfaces','robot_ws/src/fishbot_interfaces'),
            ('scripts/navigation/exact_goal_planner','robot_ws/src/fanmao_exact_goal_planner'),
            ('vendor/patches','dependencies/patches'),
        ]:
            self.assertEqual((ROOT/alias).resolve(),(ROOT/canonical).resolve())

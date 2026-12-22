"""Build real ROS interfaces in temporary directories without starting ROS nodes."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from unittest import TestCase, skipUnless


ROOT = Path(__file__).resolve().parents[2]
HUMBLE_SETUP = Path('/opt/ros/humble/setup.bash')


@skipUnless(HUMBLE_SETUP.is_file() and shutil.which('colcon'),
            'ROS Humble and colcon are required for the interface build regression')
class InterfaceBuildTests(TestCase):
    def run_command(self, command, *, env, cwd, success=True):
        result = subprocess.run(command, cwd=cwd, env=env, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                timeout=300, check=False)
        if success:
            self.assertEqual(result.returncode, 0, result.stdout)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result

    def check_installed(self, loaded_prefix, expected_prefix, checker, *, env, cwd,
                        success=True):
        # Paths are shell arguments, including checkout names containing spaces.
        script = '''set -e
source /opt/ros/humble/setup.bash
source "$1/local_setup.bash"
exec /usr/bin/python3 "$2" --installed "$3"
'''
        return self.run_command(
            ['bash', '--noprofile', '--norc', '-c', script, 'bash',
            str(loaded_prefix), str(checker), str(expected_prefix)],
            env=env, cwd=cwd, success=success)

    def check_runtime(self, checkout, expected_prefix, *, env, cwd, success=True,
                      presource=None, repeat=False):
        script = '''set -e
if [[ -n "$3" ]]; then
    source /opt/ros/humble/setup.bash
    source "$3/local_setup.bash"
fi
source "$1/tools/runtime-env.sh"
if [[ "$4" == repeat ]]; then
    source "$1/tools/runtime-env.sh"
fi
exec /usr/bin/python3 -c 'import os,sys; from pathlib import Path; assert Path(os.environ["FANMAO_LOADED_INTERFACE_INSTALL"]).resolve() == Path(sys.argv[1]).resolve()' "$2"
'''
        result = subprocess.run(
            ['bash', '--noprofile', '--norc', '-c', script, 'bash',
             str(checkout), str(expected_prefix), str(presource) if presource else '',
             'repeat' if repeat else ''], env=env, cwd=cwd,
            text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=30, check=False)
        self.assertEqual(result.stdout, '',
                         'Runtime diagnostics must not pollute the JSON-lines output: ' + result.stdout)
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stderr.strip(), 'Runtime selection must report verification or failure')
        return result

    def test_real_build_from_read_only_directory_and_relocated_source(self):
        read_only_cwd = Path('/usr/share')
        if os.access(read_only_cwd, os.W_OK):
            self.skipTest('Run as a normal user to verify an unwritable working directory')
        with tempfile.TemporaryDirectory(prefix='fanmao-interface-build-') as temporary:
            folder = Path(temporary)
            install = folder/'interface install'
            cache = folder/'interface cache'
            defaults = folder/'colcon-defaults.yaml'
            defaults.write_text('{}\n')
            # No user overlay, ROS address, uploader or production configuration.
            env = {key: value for key, value in os.environ.items()
                   if not key.startswith(('ROS_', 'RMW_', 'AMENT_', 'COLCON_',
                                          'CMAKE_', 'FANMAO_', 'FISHBOT_',
                                          'FASTRTPS_', 'FASTDDS_', 'CYCLONEDDS_'))
                   and key not in ('PYTHONPATH', 'LD_LIBRARY_PATH')}
            env.update(FANMAO_INTERFACE_INSTALL=str(install),
                       FANMAO_INTERFACE_CACHE=str(cache),
                       COLCON_DEFAULTS_FILE=str(defaults),
                       COLCON_HOME=str(folder/'colcon-home'),
                       ROS_LOG_DIR=str(folder/'ros-log'),
                       ROS_DOMAIN_ID='187', ROS_LOCALHOST_ONLY='1',
                       PYTHONDONTWRITEBYTECODE='1', PYTHONNOUSERSITE='1')

            with self.subTest('build from an unwritable working directory'):
                self.run_command(['bash', str(ROOT/'tools/build-interfaces.sh')],
                                 env=env, cwd=read_only_cwd)
                self.check_installed(install, install, ROOT/'tools/check-interfaces.py',
                                     env=env, cwd=read_only_cwd)

            with self.subTest('legacy entry reuses an existing successful build'):
                self.run_command(['bash', str(ROOT/'desktop_app/ros/build-interfaces.sh')],
                                 env=env, cwd=read_only_cwd)
                self.check_installed(install, install, ROOT/'tools/check-interfaces.py',
                                     env=env, cwd=read_only_cwd)

            with self.subTest('installed generated messages round trip without ROS initialization'):
                probe = folder/'roundtrip.py'
                probe.write_text('''import importlib
from pathlib import Path
import sys
from unittest.mock import patch
import rclpy
from rclpy.serialization import deserialize_message, serialize_message

with patch.object(rclpy, 'init', side_effect=AssertionError('must not initialize ROS')):
    from fishbot_interfaces.srv import FishBotConfig
    from fanmao_interfaces.srv import CapturePhoto
    messages = [
        FishBotConfig.Request(operation=1, key='pid_kp', value='0.6'),
        FishBotConfig.Response(success=True, restart_required=False,
                               key='pid_kp', value='0.6', message='checked'),
        CapturePhoto.Request(camera_ip='192.0.2.1', task_id='offline-task',
                             station_id='offline-station'),
        CapturePhoto.Response(success=True, path='/offline/capture.jpg', message='checked'),
    ]
    for message in messages:
        origin = Path(importlib.import_module(type(message).__module__).__file__).resolve()
        assert origin.is_relative_to(Path(sys.argv[1]).resolve()), origin
        assert deserialize_message(serialize_message(message), type(message)) == message
print('Both service request/response types serialize from the selected install prefix')
''')
                script = '''set -e
source /opt/ros/humble/setup.bash
source "$1/local_setup.bash"
exec /usr/bin/python3 "$2" "$1"
'''
                self.run_command(['bash', '--noprofile', '--norc', '-c', script, 'bash',
                                  str(install), str(probe)], env=env, cwd=read_only_cwd)

            with self.subTest('loaded interface from a different prefix is rejected'):
                other_install = folder/'other install'
                shutil.copytree(install, other_install, symlinks=True)
                self.check_installed(install, other_install, ROOT/'tools/check-interfaces.py',
                                     env=env, cwd=read_only_cwd, success=False)

            with self.subTest('same install and cache accept a relocated source checkout'):
                checkout = folder/'relocated checkout'
                shutil.copytree(ROOT/'tools', checkout/'tools',
                                ignore=shutil.ignore_patterns('__pycache__'))
                shutil.copytree(ROOT/'dependencies', checkout/'dependencies')
                for name in ('fishbot_interfaces', 'fanmao_interfaces'):
                    shutil.copytree(ROOT/'robot_ws/src'/name, checkout/'robot_ws/src'/name,
                                    ignore=shutil.ignore_patterns('__pycache__'))
                self.run_command(['bash', str(checkout/'tools/build-interfaces.sh')],
                                 env=env, cwd=read_only_cwd)
                self.check_installed(install, install, checkout/'tools/check-interfaces.py',
                                     env=env, cwd=read_only_cwd)

            workspace_install = checkout/'robot_ws/install'
            workspace_install.symlink_to(other_install, target_is_directory=True)
            runtime_env = {key: value for key, value in env.items()
                           if key != 'FANMAO_INTERFACE_INSTALL'}
            runtime_env['XDG_DATA_HOME'] = str(folder/'user data')
            fallback_install = Path(runtime_env['XDG_DATA_HOME'])/'fanmao/ros-interfaces/install'
            fallback_install.parent.mkdir(parents=True)
            fallback_install.symlink_to(install, target_is_directory=True)

            with self.subTest('explicit interface prefix overrides a complete workspace'):
                self.check_runtime(checkout, install, env=env, cwd=read_only_cwd)

            with self.subTest('an already sourced explicit prefix remains preferred'):
                self.check_runtime(checkout, install, env=env, cwd=read_only_cwd,
                                   presource=install)

            with self.subTest('sourcing the runtime twice preserves the selected interface prefix'):
                self.check_runtime(checkout, install, env=env, cwd=read_only_cwd,
                                   repeat=True)

            with self.subTest('complete workspace is selected when no prefix is explicit'):
                self.check_runtime(checkout, other_install, env=runtime_env, cwd=read_only_cwd)

            with self.subTest('an explicit missing prefix is not silently replaced by the workspace'):
                self.check_runtime(checkout, folder/'missing explicit install',
                                   env={**runtime_env,
                                        'FANMAO_INTERFACE_INSTALL': str(folder/'missing explicit install')},
                                   cwd=read_only_cwd, success=False)

            with self.subTest('a workspace missing one interface uses the standalone fallback'):
                (other_install/'share/fanmao_interfaces/package.xml').unlink()
                self.check_runtime(checkout, install, env=runtime_env, cwd=read_only_cwd)

            with self.subTest('packaged runtime without a workspace uses the standalone fallback'):
                workspace_install.unlink()
                self.check_runtime(checkout, install, env=runtime_env, cwd=read_only_cwd)

            with self.subTest('runtime without any interface installation fails clearly'):
                fallback_install.unlink()
                self.check_runtime(checkout, fallback_install, env=runtime_env,
                                   cwd=read_only_cwd, success=False)

            with self.subTest('full workspace build supports a custom symlink installation'):
                symlink_install = folder/'symlink install'
                self.run_command(
                    ['bash', str(checkout/'tools/build-robot.sh'),
                     '--packages-select', 'fishbot_interfaces', 'fanmao_interfaces',
                     '--build-base', str(folder/'full build'),
                     '--install-base', str(symlink_install), '--symlink-install'],
                    env=env, cwd=checkout)
                self.check_installed(symlink_install, symlink_install,
                                     checkout/'tools/check-interfaces.py',
                                     env=env, cwd=checkout)

            with self.subTest('an unlocked protocol edit fails before compilation'):
                caches_before = {path: (path.stat().st_mtime_ns, path.read_bytes())
                                 for path in cache.rglob('CMakeCache.txt')}
                installed_schema = install/'share/fanmao_interfaces/srv/CapturePhoto.srv'
                schema_before = installed_schema.read_bytes()
                source = checkout/'robot_ws/src/fanmao_interfaces/srv/CapturePhoto.srv'
                source.write_text(source.read_text() + 'string incompatible_field\n')
                self.run_command(['bash', str(checkout/'tools/build-interfaces.sh')],
                                 env=env, cwd=read_only_cwd, success=False)
                self.assertEqual(installed_schema.read_bytes(), schema_before)
                caches_after = {path: (path.stat().st_mtime_ns, path.read_bytes())
                                for path in cache.rglob('CMakeCache.txt')}
                self.assertEqual(caches_after, caches_before,
                                 'Protocol validation must fail before creating or changing CMake builds')

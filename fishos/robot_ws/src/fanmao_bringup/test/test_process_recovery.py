"""Process ownership tests; spawned processes only sleep, never connect to ROS."""
from dataclasses import replace
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from fanmao_bringup.process_recovery import Process, abandoned_processes, is_abandoned, read_process, recover_abandoned, service_environment


class ProcessRecoveryTests(unittest.TestCase):
    def process(self, **changes):
        return replace(Process(900000011, 1, 900000012, '123', os.getuid(), 'S',
            '/opt/ros/humble/lib/nav2_amcl/amcl',
            ('amcl', '--ros-args', '-r', '__node:=amcl', '--params-file', '/tmp/project/config/fishbot-localization.yaml'),
            {'ROS_DOMAIN_ID': '187'}), **changes)

    def eligible(self, process, processes=None):
        return is_abandoned(process, processes or {}, Path('/tmp/project'), '187', os.getuid())

    def test_legacy_requires_exact_project_binary_dead_session_and_reparenting(self):
        process = self.process()
        self.assertTrue(self.eligible(process))
        for changes in ({'executable': '/tmp/amcl'}, {'args': ('amcl',)},
                        {'env': {'ROS_DOMAIN_ID': '0'}}, {'uid': os.getuid()+1},
                        {'session': process.pid}, {'ppid': 900000014},
                        {'args': process.args + ('-r', '__ns:=/other')}, {'state': 'Z'}):
            self.assertFalse(self.eligible(replace(process, **changes)), changes)
        leader = self.process(pid=process.session)
        self.assertFalse(self.eligible(process, {leader.pid: leader}))
        parent = self.process(pid=900000013, executable='/lib/systemd/systemd', args=('systemd', '--user'))
        self.assertTrue(self.eligible(replace(process, ppid=parent.pid), {parent.pid: parent}))

    def test_live_owner_other_project_service_and_domain_are_preserved(self):
        owner = self.process(pid=900000001, started='10')
        env = {'ROS_DOMAIN_ID': '187', 'FANMAO_ROS_ROOT': '/tmp/project',
               'FANMAO_ROS_SERVICE': 'navigation', 'FANMAO_ROS_OWNER': f'{owner.pid}:10'}
        process = self.process(env=env)
        self.assertFalse(self.eligible(process, {owner.pid: owner}))
        self.assertTrue(self.eligible(process))
        self.assertTrue(self.eligible(process, {owner.pid: replace(owner, started='11')}))
        for changes in ({'FANMAO_ROS_ROOT': '/tmp/other'}, {'FANMAO_ROS_SERVICE': 'agent'},
                        {'FANMAO_ROS_SERVICE': 'lidar'}, {'ROS_DOMAIN_ID': '0'},
                        {'FANMAO_ROS_OWNER': 'invalid'}):
            self.assertFalse(self.eligible(replace(process, env={**env, **changes})))

    def test_environment_records_owner_identity_only_for_navigation_services(self):
        env = service_environment('/tmp/project', 'localization')
        self.assertEqual(env['FANMAO_ROS_OWNER'], f'{os.getpid()}:{read_process(os.getpid()).started}')
        self.assertEqual(env['FANMAO_ROS_ROOT'], '/tmp/project')
        self.assertNotIn('FANMAO_ROS_OWNER', service_environment('/tmp/project', 'agent'))
        with patch.dict(os.environ, {'FANMAO_ROS_OWNER': '123:45'}):
            self.assertNotIn('FANMAO_ROS_OWNER', service_environment('/tmp/project', 'lidar'))

    def test_real_pidfd_cleanup_preserves_live_owner_and_other_domain(self):
        with tempfile.TemporaryDirectory() as root:
            env = {**service_environment(root, 'localization'), 'ROS_DOMAIN_ID': '187'}
            orphan_env = {**env, 'FANMAO_ROS_OWNER': '900000001:10'}
            children = []
            try:
                for child_env in (orphan_env, env, {**orphan_env, 'ROS_DOMAIN_ID': '0'}):
                    children.append(subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'], env=child_env,
                                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
                self.assertEqual([p.pid for p in abandoned_processes(root, '187')], [children[0].pid])
                self.assertEqual(recover_abandoned(root, '187', lambda: True), [])
                self.assertIsNone(children[0].poll())
                # A stale PID identity must never be signalled, even if its PID exists.
                candidate = replace(read_process(children[0].pid), started='wrong-start-time')
                with patch('fanmao_bringup.process_recovery.abandoned_processes', return_value=[candidate]):
                    self.assertEqual(recover_abandoned(root, '187'), [])
                self.assertIsNone(children[0].poll())
                result = recover_abandoned(root, '187')
                self.assertIn(f'PID {children[0].pid}', result[0])
                children[0].wait(timeout=3)
                self.assertIsNone(children[1].poll())
                self.assertIsNone(children[2].poll())
                self.assertEqual(recover_abandoned(root, '187'), [])
            finally:
                for child in children:
                    if child.poll() is None: child.terminate()
                    child.wait(timeout=3)


if __name__ == '__main__': unittest.main()

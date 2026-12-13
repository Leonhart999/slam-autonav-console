"""插件分层后的独立导入、设置隔离和路由优先级。"""
import asyncio
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from fastapi import FastAPI

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from robot_console import plugin_market, plugins  # noqa: E402


class PluginSplitTests(unittest.TestCase):
    def test_market_and_storage_import_without_http_or_manager(self):
        # 使用全新解释器，避免先前导入的门面掩盖反向依赖。
        code = """
import sys
from robot_console import plugin_market, plugin_state
assert 'robot_console.plugins' not in sys.modules
assert 'robot_console.plugin_runtime' not in sys.modules
assert 'fastapi' not in sys.modules
from robot_console import plugins
assert plugin_market.PluginError is plugins.PluginError
assert plugin_market.read_manifest is plugins.read_manifest
assert plugin_state.StateFile is plugins.StateFile
"""
        subprocess.run([sys.executable, '-c', code], cwd=Path(__file__).resolve().parents[1], check=True)

    def test_plugin_routes_win_and_live_settings_stay_private(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = Path(tmp.name) / 'plugins' / 'split_test'
        folder.mkdir(parents=True)
        (folder / 'plugin.yaml').write_text("""id: split_test
name: Split Test
api: 1
version: 1.0.0
backend: {module: backend}
settings:
  - {key: token, type: secret}
  - {key: count, type: integer, min: 0, default: 3}
""")
        (folder / 'backend.py').write_text("""def setup(ctx):
    @ctx.router.get('/jobs')
    def custom_jobs():
        return {'api': ctx.api_version, 'count': ctx.settings()['count']}
""")
        cfg = {'paths': {'data_root': tmp.name}, 'plugins': {'dirs': [str(folder.parent)]}}
        with mock.patch.dict(os.environ, {plugins.NO_PLUGINS_ENV: ''}):
            manager = plugins.PluginManager(cfg)
        manager.set_enabled('split_test', True)
        app = FastAPI()
        self.addCleanup(sys.modules.pop, plugins.MODULE_PREFIX + '.split_test', None)
        self.addCleanup(manager.shutdown)
        plugins.register_plugin_routes(app, manager)
        self.assertIsInstance(manager.market, plugin_market.PluginMarket)
        ctx = manager.get('split_test').context
        self.assertIsInstance(ctx.jobs, plugins.PluginJobs)

        def call(method, path, data=None):
            return asyncio.run(plugins.asgi_request(app, method, path, data))

        jobs = '/api/ext/split_test/jobs'
        settings = '/api/plugins/split_test/settings'
        self.assertEqual(call('GET', jobs), (200, {'api': 1, 'count': 3}))
        status, body = call('GET', jobs + '/missing')
        self.assertEqual(status, 404)
        self.assertEqual(body['detail']['code'], 'plugin_job_not_found')
        self.assertEqual(call('PUT', settings, {'values': {'token': 'private', 'count': 5}}),
                         (200, {'values': {'count': 5}, 'secrets': {'token': True}}))
        self.assertEqual(call('GET', jobs), (200, {'api': 1, 'count': 5}))
        self.assertEqual(call('PUT', settings, {'values': {'token': 'new', 'count': -1}})[0], 400)
        self.assertEqual(ctx.settings(), {'token': 'private', 'count': 5})
        self.assertEqual(call('GET', settings), (200, {'values': {'count': 5}, 'secrets': {'token': True}}))
        self.assertNotIn('private', str(call('GET', '/api/plugins')))
        self.assertEqual(call('PUT', settings, {'clear': ['token']})[1]['secrets'], {'token': False})
        self.assertEqual(ctx.settings()['token'], '')

"""Plugins: folders with a plugin.yaml that add backend routes, pages and settings to the console.

Developer guide: docs/plugins.md and docs/plugin-guidelines.md.

A plugin is a folder <plugins dir>/<id>/ with
  plugin.yaml     manifest (id, api, version, name, description, backend, frontend, settings)
  <module>.py     optional backend, or a package <module>/; must define setup(ctx)
  <dir>/...       optional frontend: a pre-built script that calls window.RobotConsole.register()

Trust model: a plugin's Python code runs inside the console process with the console's rights. Therefore
  - scanning only reads plugin.yaml, it never imports code;
  - a newly found plugin is disabled until the user enables it on the Plugins page, and enabling takes effect
    at the next console start (no hot loading);
  - ROBOT_CONSOLE_NO_PLUGINS=1 starts the console without loading any plugin;
  - a plugin that fails to import or whose setup() raises is reported on the page; the console keeps running.

Enabled flags and settings live in one JSON state file (mode 0600). Secret settings are never sent to the
browser: the settings route only says whether they are set.

Python packages (manifest `python.requirements`) go into a venv of their own per plugin (PythonEnvs), installed
when the user presses Install on the Plugins page; the console's own environment is never changed. Plugin code
uses those packages in worker processes (ctx.jobs / ctx.run_python), never by importing them into the console.
"""
# 保留原有导入路径与进程、文件操作的测试入口。
import os
import subprocess

from .display_paths import shown
from .bundled import BUNDLED_PLUGIN_IDS
from .plugin_api import ApiCallError, ConsoleApi, asgi_request, multipart_body
from .plugin_common import PluginError
from .plugin_context import PluginContext, PluginLog, emit
from .plugin_envs import PythonEnvs, base_python, clean_env, requirements_digest
from .plugin_jobs import JOB_ACTIVE, JOB_ID_RE, PluginJobs
from .plugin_manifest import (ID_RE, KEY_RE, MANIFEST, MAX_LENGTH, MAX_REQUIREMENTS, MODULE_RE, PLUGIN_API,
                              REQ_RE, SETTING_TYPES, SUPPORTED_APIS, check_value, read_manifest)
from .plugin_routes import register_plugin_routes
from .plugin_runtime import MODULE_PREFIX, NO_PLUGINS_ENV, PluginRecord, PluginRuntime
from .plugin_state import StateFile

__all__ = [
    'ApiCallError', 'ConsoleApi', 'PluginContext', 'PluginError', 'PluginJobs', 'PluginLog', 'PluginManager',
    'PluginRecord', 'PythonEnvs', 'StateFile', 'asgi_request', 'base_python', 'check_value', 'clean_env',
    'emit', 'multipart_body', 'read_manifest', 'register_plugin_routes', 'requirements_digest', 'shown',
    'BUNDLED_PLUGIN_IDS', 'ID_RE', 'JOB_ACTIVE', 'JOB_ID_RE', 'KEY_RE', 'MANIFEST', 'MAX_LENGTH',
    'MAX_REQUIREMENTS', 'MODULE_PREFIX', 'MODULE_RE', 'NO_PLUGINS_ENV', 'PLUGIN_API', 'REQ_RE',
    'SETTING_TYPES', 'SUPPORTED_APIS', 'os', 'subprocess',
]


def _create_jobs(ctx):
    # 首次访问 ctx.jobs 时才恢复该插件的任务；构造失败由加载流程单独隔离。
    return PluginJobs(ctx)


class PluginManager(PluginRuntime):
    """兼容原有构造接口，组装运行期服务和任务队列。"""

    def __init__(self, cfg, logger=None):
        super().__init__(cfg, logger, create_jobs=_create_jobs)

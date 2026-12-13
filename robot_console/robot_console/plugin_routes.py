"""插件管理、市场、静态资源与通用任务 HTTP 路由。"""
from fastapi import Body, HTTPException, Request
from fastapi.responses import FileResponse

from .plugin_common import PluginError
from .plugin_market import PluginMarket


def register_job_routes(router, jobs, ctx):
    """Generic routes of the jobs on the plugin's router (/api/ext/<id>/jobs...)."""

    @router.get('/jobs')
    def jobs_list(kind: str | None = None):
        return {'python': ctx.python_status(), 'jobs': jobs.list(kind)}

    @router.get('/jobs/{jid}')
    def jobs_get(jid: str):
        return jobs.view(jobs.get(jid), result=True)

    @router.post('/jobs/{jid}/cancel')
    def jobs_cancel(jid: str):
        return jobs.cancel(jid)

    @router.delete('/jobs/{jid}')
    def jobs_remove(jid: str):
        jobs.remove(jid)
        return {'ok': True}

    @router.get('/jobs/{jid}/log')
    def jobs_log(jid: str):
        return jobs.log(jid)

    @router.get('/jobs/{jid}/files/{name:path}')
    def jobs_file(jid: str, name: str):
        full = jobs.file(jid, name)
        if full is None:
            raise ctx._core_error(404, 'plugin_job_file_missing', name=name)
        return FileResponse(full, headers={'Cache-Control': 'no-store'})


def register_plugin_routes(app, plugins):
    """Plugin management routes, the plugins' own routes (/api/ext/<id>/...) and their frontend files
    (/ext/<id>/...). Call after every core route and before the web page is mounted at '/'."""

    def fail(e):
        return HTTPException(e.status, detail={'code': e.code, 'params': e.params})

    market = PluginMarket(plugins, plugins.cfg)
    plugins.market = market

    @app.get('/api/plugins')
    def list_plugins():
        return plugins.list()

    # -- plugin market (robot_console/plugin_market.py) --

    @app.get('/api/plugins/market')
    def plugin_market(refresh: bool = False):
        return market.view(refresh=refresh)

    @app.post('/api/plugins/market/upload')
    async def plugin_market_upload(request: Request, name: str = ''):
        try:
            return await market.install_upload(request.stream(), name)
        except PluginError as e:
            raise fail(e)

    @app.post('/api/plugins/market/{pid}/install')
    def plugin_market_install(pid: str):
        try:
            return market.install(pid)
        except PluginError as e:
            raise fail(e)

    @app.delete('/api/plugins/{pid}')
    def plugin_uninstall(pid: str, purge: bool = False):
        try:
            return market.uninstall(pid, purge=purge)
        except PluginError as e:
            raise fail(e)

    @app.post('/api/plugins/rescan')
    def rescan_plugins():
        return plugins.scan()

    @app.put('/api/plugins/{pid}/enabled')
    def set_plugin_enabled(pid: str, body: dict = Body(...)):
        if not isinstance(body.get('enabled'), bool):
            raise fail(PluginError('plugin_setting_type', key='enabled', type='boolean'))
        try:
            return plugins.set_enabled(pid, body['enabled'])
        except PluginError as e:
            raise fail(e)

    @app.get('/api/plugins/{pid}/settings')
    def get_plugin_settings(pid: str):
        try:
            return plugins.settings_view(pid)
        except PluginError as e:
            raise fail(e)

    @app.put('/api/plugins/{pid}/settings')
    def put_plugin_settings(pid: str, body: dict = Body(...)):
        clear = body.get('clear') or []
        if not isinstance(clear, list) or not all(isinstance(k, str) for k in clear):
            raise fail(PluginError('plugin_setting_type', key='clear', type='list'))
        try:
            return plugins.save_settings(pid, body.get('values') or {}, clear)
        except PluginError as e:
            raise fail(e)

    @app.post('/api/plugins/{pid}/python/install')
    def install_plugin_python(pid: str):
        try:
            return plugins.install_python(pid)
        except PluginError as e:
            raise fail(e)

    @app.delete('/api/plugins/{pid}/python')
    def remove_plugin_python(pid: str):
        try:
            return plugins.remove_python(pid)
        except PluginError as e:
            raise fail(e)

    @app.get('/api/plugins/{pid}/python/log')
    def plugin_python_log(pid: str):
        try:
            plugins.python_of(pid)
        except PluginError as e:
            raise fail(e)
        return {'text': plugins.envs.log(pid)}

    @app.get('/ext/{pid}/{path:path}')
    def plugin_asset(pid: str, path: str):
        full = plugins.asset(pid, path)
        if full is None:
            raise fail(PluginError('plugin_asset_missing', status=404, id=pid, path=path))
        # Plugin files keep their names across versions: always revalidate
        return FileResponse(full, headers={'Cache-Control': 'no-cache'})

    plugins.load(app)

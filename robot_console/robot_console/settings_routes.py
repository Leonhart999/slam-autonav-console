"""设置页的 HTTP 请求约束、错误转换和路由绑定。"""
from fastapi import APIRouter, Body, Depends, Request
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute

from .settings_common import error, invalid


def require_json(request: Request):
    """Browsers send `application/json` cross-site only after a CORS preflight, which this server never grants, so
    a page on another site cannot submit a form to these routes."""
    if request.headers.get('content-type', '').split(';')[0].strip().lower() != 'application/json':
        raise error(415, 'settings_json_required')


class SettingsRoute(APIRoute):
    def get_route_handler(self):
        handle = super().get_route_handler()

        async def route(request):
            try:
                return await handle(request)
            except RequestValidationError as exc:
                if self.path.endswith('/import'):
                    raise error(422, 'settings_import_invalid', reason='type') from None
                key = 'force' if self.path.endswith('/update') else 'body'
                raise invalid(key, 'type') from exc
        return route


def attach_settings_routes(app, settings, updates, *, storage_info, about_info, check_network):
    router = APIRouter(prefix='/api/settings', route_class=SettingsRoute)

    @router.get('')
    def get_settings():
        return settings.get()

    json_only = [Depends(require_json)]

    @router.put('', dependencies=json_only)
    def put_settings(body: dict = Body(...)):
        settings.require_target()
        for key in body:
            if key not in ('set', 'reset'):
                raise error(422, 'setting_unknown', key=key)
        return settings.apply(body.get('set', {}), body.get('reset', []))

    @router.post('/reset_all', dependencies=json_only)
    def reset_all():
        return settings.reset_all()

    @router.get('/export')
    def export_settings():
        return settings.export()

    @router.post('/import', dependencies=json_only)
    def import_settings(body: dict = Body(...)):
        return settings.import_yaml(body.get('console_yaml'))

    @router.get('/storage')
    def get_storage():
        return storage_info()

    @router.get('/about')
    def get_about():
        return about_info()

    @router.get('/update')
    def get_update(force: bool = False):
        return updates.get(force)

    @router.post('/network_test', dependencies=json_only)
    def network_test(body: dict = Body(...)):
        return check_network(body)

    app.include_router(router)

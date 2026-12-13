"""插件组件共享的错误和路径处理。"""
import os


class PluginError(Exception):
    """A problem with one plugin, reported to the page as {code, params}."""

    def __init__(self, code, status=400, **params):
        super().__init__(code)
        self.code = code
        self.status = status
        self.params = params


def _inside(base, rel, field):
    """rel resolved inside base; '..' or absolute paths are refused."""
    if not isinstance(rel, str) or not rel or os.path.isabs(rel) or '\\' in rel:
        raise PluginError('plugin_manifest_field', field=field)
    path = os.path.realpath(os.path.join(base, rel))
    if path != os.path.realpath(base) and not path.startswith(os.path.realpath(base) + os.sep):
        raise PluginError('plugin_manifest_field', field=field)
    return path

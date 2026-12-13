"""设置各模块共用的字段访问、错误格式和显示格式。"""
from datetime import datetime, timezone

from fastapi import HTTPException

MISSING = object()
GITHUB = 'https://api.github.com'


def error(status, code, **params):
    return HTTPException(status, detail={'code': code, 'params': params})


def invalid(key, reason, **limits):
    return error(422, 'setting_invalid', key=key, reason=reason, **limits)


def lookup(tree, key, default=None):
    for part in key.split('.'):
        if not isinstance(tree, dict) or part not in tree:
            return default
        tree = tree[part]
    return tree


def now_iso():
    return datetime.now(timezone.utc).isoformat()

"""发行版比较和单个控制台实例的版本检查缓存。"""
import http.client
import json
import re
import threading
import time
import urllib.error

from .settings_common import GITHUB, now_iso
from .settings_proxy import urlopen
from .version import REPO, VERSION


def version_key(version):
    match = re.fullmatch(r'(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?', version)
    if not match:
        raise ValueError('Invalid release version')
    pre = match[4]
    parts = [(0, int(s)) if s.isdigit() else (1, s) for s in pre.split('.')] if pre else []
    return tuple(map(int, match.groups()[:3])), pre is None, parts


class UpdateCheck:
    def __init__(self, proxy, *, fetch=urlopen, clock=time.monotonic):
        self.fetch = fetch
        self.clock = clock
        self.proxy = proxy
        self.lock = threading.Lock()
        self.cached = None
        self.checked = 0

    def get(self, force):
        with self.lock:
            if self.cached and self.clock() - self.checked < (30 if force else 6 * 3600):
                return self.cached
            result = dict(current=VERSION, latest=None, newer=False, url=None, published_at=None,
                          checked_at=now_iso(), error=None)
            try:
                with self.fetch(f'{GITHUB}/repos/{REPO}/releases/latest', self.proxy, 10) as response:
                    release = json.load(response)
                latest = release['tag_name'].removeprefix('v')
                newer = version_key(latest) > version_key(VERSION)
                result.update(latest=latest, newer=newer, url=release.get('html_url'),
                              published_at=release.get('published_at'))
            except urllib.error.HTTPError as exc:
                result['error'] = f'http_{exc.code}'
                exc.close()
            except (OSError, http.client.HTTPException):
                result['error'] = 'network'
            except (ValueError, KeyError, AttributeError, TypeError, RecursionError):
                result['error'] = 'parse'
            self.cached, self.checked = result, self.clock()
            return result

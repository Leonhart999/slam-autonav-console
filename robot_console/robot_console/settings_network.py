"""用运行配置或尚未保存的输入并发探测各服务，按配置顺序汇总市场结果。"""
import http.client
import os
import socket
import ssl
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

from .plugin_market import DEFAULT_INDEX_URLS
from .settings_common import GITHUB, invalid, lookup
from .settings_proxy import urlopen
from .settings_validation import location

PYPI = 'https://pypi.org/simple/'


def probe_error(exc):
    """Short code for why a probe failed: timeout, dns, refused, reset, tls or network (anything else)."""
    reason = exc.reason if isinstance(exc, urllib.error.URLError) else exc
    if isinstance(reason, (socket.timeout, TimeoutError)):
        return 'timeout'
    if isinstance(reason, socket.gaierror):
        return 'dns'
    if isinstance(reason, ConnectionRefusedError):
        return 'refused'
    if isinstance(reason, (ConnectionResetError, ConnectionAbortedError)):
        return 'reset'
    if isinstance(reason, ssl.SSLError):
        return 'tls'
    if isinstance(reason, str) and 'timed out' in reason:
        return 'timeout'
    return 'network'


def network_probe(target, url, proxy, *, fetch=urlopen, clock=time.monotonic):
    result = dict(target=target, url=url, ok=False, ms=0, status=None, error=None)
    if target == 'market' and not url.startswith(('https://', 'http://')):
        path = url
        if url.startswith('file://'):
            parts = urlsplit(url)
            authority = '//' + parts.netloc if parts.netloc and parts.netloc != 'localhost' else ''
            path = urllib.request.url2pathname(authority + parts.path)
        result['ok'] = os.path.isfile(path)
        if not result['ok']:
            result['error'] = 'missing'
        return result
    start = clock()
    try:
        with fetch(url, proxy, 8) as response:
            result.update(ok=True, status=response.status)
    except urllib.error.HTTPError as exc:
        result.update(status=exc.code, error=f'http_{exc.code}')
        exc.close()
    except (OSError, http.client.HTTPException, ValueError) as exc:
        result['error'] = probe_error(exc)
    result['ms'] = round(1000 * (clock() - start))
    return result


def market_summary(attempts):
    """One result for the plugin market out of the probes of its indexes (in configured order). Like the market
    itself, the first index that answers wins and its URL is shown; when none does, the first index's failure is
    shown. `attempts` lists every index with its own ms, status and error."""
    chosen = next((a for a in attempts if a['ok']), attempts[0])
    return dict(chosen, attempts=[{k: a[k] for k in ('url', 'ok', 'ms', 'status', 'error')} for a in attempts])


def configured_proxy(cfg):
    return lookup(cfg, 'plugins.market.proxy') or lookup(cfg, 'plugins.pip.proxy') or ''


def check_network(cfg, body, market_proxy, *, probe=network_probe):
    for key in ('proxy', 'pip_proxy', 'pip_index_url', 'market_index_url'):
        if key in body:
            location(key, body[key])
    indexes = lookup(cfg, 'plugins.market.index_urls') or DEFAULT_INDEX_URLS
    pip_proxy = lookup(cfg, 'plugins.pip.proxy') or ''
    if 'market_index_urls' in body:         # every index of the form, in order
        urls = body['market_index_urls']
        if not isinstance(urls, list) or not 1 <= len(urls) <= 8:
            raise invalid('market_index_urls', 'type')
        for url in urls:
            location('market_index_urls', url)
        market_urls = list(urls)
    elif 'market_index_url' in body:
        market_urls = [body['market_index_url']]
    else:
        market_urls = list(indexes)
    targets = [('market', url, body.get('proxy', market_proxy)) for url in market_urls] + [
        ('pip', body.get('pip_index_url', lookup(cfg, 'plugins.pip.index_url')) or PYPI,
         body.get('pip_proxy', body.get('proxy', pip_proxy))),
        ('github', GITHUB, body.get('proxy', market_proxy))]
    # All probes run at once (the slowest bounds the wait); the market result is then picked in index order.
    with ThreadPoolExecutor(max_workers=len(targets)) as pool:
        probes = [pool.submit(probe, *target) for target in targets]
        done = [job.result() for job in probes]
    count = len(market_urls)
    return {'results': [market_summary(done[:count]), *done[count:]]}

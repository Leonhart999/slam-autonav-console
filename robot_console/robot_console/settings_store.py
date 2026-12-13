"""原始 YAML 的读写、回读校验、备份轮换和跨进程文件锁。"""
import contextlib
import io
import os
import re
import shutil
import stat
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import yaml
from fastapi import HTTPException

from .settings_common import MISSING, error

try:
    from ruamel.yaml import YAML
    from ruamel.yaml.error import YAMLError as RoundTripError
    from ruamel.yaml.resolver import VersionedResolver
except ImportError:
    YAML = None
    RoundTripError = yaml.YAMLError
else:
    class ConsoleResolver(VersionedResolver):
        @property
        def versioned_resolver(self):
            return yaml.SafeLoader.yaml_implicit_resolvers


HEADER = '# Written by the console settings page. Merged onto config/console.yaml.\n'


def assign(tree, key, value):
    """Copy each edited branch so a YAML alias elsewhere keeps its original contents."""
    head, dot, tail = key.partition('.')
    if dot:
        child = tree.get(head)
        if not isinstance(child, dict):
            if value is MISSING:
                return
            if head in tree and child is not None:
                raise error(500, 'settings_file_error', reason='write')
            child = {}
        # CommentedMap.copy() carries YAML comments and formatting onto the detached branch.
        branch = child.copy()
        assign(branch, tail, value)
        value = branch if branch else MISSING
    if value is MISSING:
        # A YAML << merge would reintroduce a deleted key on the next load.
        # Materialize the siblings in this branch and leave the anchor's source intact.
        if getattr(tree, '_yaml_merge', None):
            siblings = list(tree.items())
            del tree._yaml_merge
            tree.update(siblings)
        tree.pop(head, None)
    else:
        tree[head] = value


def read_text(path):
    if path is None:
        return ''
    try:
        return path.read_text(encoding='utf-8')
    except FileNotFoundError:
        return ''
    except (OSError, UnicodeError):
        raise error(500, 'settings_file_error', reason='read') from None


def mapping_text(text, lenient=False):
    """Parse a YAML mapping. Empty and `null` documents are an empty mapping. lenient: like config.load
    (`safe_load(...) or {}`), any falsy document ([], '', 0, false) is empty too - used for the override file
    itself, so a file the console already starts with never stops it from starting; imports stay strict."""
    loader = yaml.SafeLoader(text)
    try:
        node = loader.get_single_node()
        if node is None or node.tag == 'tag:yaml.org,2002:null':
            return {}
        if not lenient and not isinstance(node, yaml.MappingNode):
            raise ValueError('mapping')
        result = loader.construct_document(node)
        if lenient and not result:
            return {}
        if not isinstance(result, dict):
            raise ValueError('mapping')
        return result
    finally:
        loader.dispose()


def read_mapping(text):
    try:
        return mapping_text(text, lenient=True)
    except (ValueError, yaml.YAMLError, RecursionError, TypeError, OverflowError):
        raise error(500, 'settings_file_error', reason='read') from None


def yaml_text(document):
    return yaml.safe_dump(document, sort_keys=False, allow_unicode=True)


def render(original, changes):
    """Match config.load's YAML 1.1 scalar rules when round-tripping comments."""
    if YAML is None:
        document = read_mapping(original)
        for key, value in changes.items():
            assign(document, key, value)
        return HEADER + yaml_text(document) if document else HEADER
    codec = YAML(typ='rt')
    codec.Resolver = ConsoleResolver
    codec.version = (1, 1)
    codec.preserve_quotes = True
    document = codec.load(original)
    preamble = ''
    if document is None:
        document = {}
        # keep a comment-only file's comments; a `null` document becomes an empty mapping
        comments = ''.join(line for line in original.splitlines(True) if line.lstrip().startswith('#'))
        preamble = comments.rstrip() + '\n' if comments.strip() else HEADER
    for key, value in changes.items():
        assign(document, key, value)
    if not document:
        return HEADER
    stream = io.StringIO()
    codec.dump(document, stream)
    result = stream.getvalue()
    if not original.lstrip().startswith('%YAML'):
        result = result.removeprefix('%YAML 1.1\n---\n')
    return preamble + result


def backup(path):
    pattern = re.compile(re.escape(path.name) + r'\.bak_(\d{8}_\d{6})$')
    backups = sorted(p for p in path.parent.iterdir() if pattern.fullmatch(p.name) and p.is_file())
    stamp = datetime.now().replace(microsecond=0)
    if backups:
        # Multiple saves can land in one second. Keep each revision under a distinct, sortable name.
        latest = datetime.strptime(backups[-1].name[-15:], '%Y%m%d_%H%M%S')
        stamp = max(stamp, latest + timedelta(seconds=1))
    dest = path.with_name(path.name + stamp.strftime('.bak_%Y%m%d_%H%M%S'))
    # owner-only from the first byte: backups may hold proxy credentials
    fd = os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'wb') as out, open(path, 'rb') as src:
        shutil.copyfileobj(src, out)
    shutil.copystat(path, dest)
    os.chmod(dest, 0o600)
    for old in backups[:-4]:
        old.unlink()


def write_config(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.exists()
    mode = stat.S_IMODE(path.stat().st_mode) if exists else 0o600   # new file: may hold proxy credentials
    temp = tempfile.NamedTemporaryFile(dir=path.parent, mode='w', encoding='utf-8', newline='\n',
                                       delete=False)
    try:
        with temp:
            temp.write(text)
            temp.flush()
            os.fsync(temp.fileno())
        os.chmod(temp.name, mode)
        if exists:
            backup(path)
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def checked_render(original, changes, expected, *, renderer=render):
    """Render, then read the result back the way config.load does: a round trip that changes any value (YAML
    version directives, ruamel quirks) falls back to a plain PyYAML rewrite, which drops comments but keeps values."""
    try:
        text = renderer(original, changes)
        if read_mapping(text) == expected:
            return text
    except HTTPException:          # the round trip produced something the console could not read back
        pass
    text = HEADER + yaml_text(expected) if expected else HEADER
    if read_mapping(text) != expected:
        raise error(500, 'settings_file_error', reason='write')
    return text


@contextlib.contextmanager
def file_lock(path):
    """Serialize read-modify-write of the override file between console instances sharing it (Linux): an
    exclusive flock on the folder that holds it, so no lock file is left next to the user's configuration."""
    try:
        import fcntl
    except ImportError:            # not on Linux: the per-instance lock still applies
        yield
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path.parent, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)               # closing the descriptor releases the lock


def save_overrides(path, original, changes, user, *, renderer=render):
    if changes or (not user and original != HEADER):
        try:
            write_config(path, checked_render(original, changes, user, renderer=renderer))
        except (OSError, ValueError, TypeError, OverflowError, RoundTripError, yaml.YAMLError):
            raise error(500, 'settings_file_error', reason='write') from None

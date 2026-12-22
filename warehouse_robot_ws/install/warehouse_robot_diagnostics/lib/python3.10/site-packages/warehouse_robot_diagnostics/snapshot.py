"""Build deterministic, secret-safe configuration evidence."""

from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess


SCHEMA_VERSION = 'warehouse-configuration/v1'
ENVIRONMENT_ALLOWLIST = (
    'ROS_DISTRO',
    'ROS_DOMAIN_ID',
    'RMW_IMPLEMENTATION',
)


def sha256_file(path):
    """Return a file SHA-256 without loading large assets into memory."""
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(65536), b''):
            digest.update(chunk)
    return digest.hexdigest()


def git_identity(workspace_root):
    """Return commit and dirty state, or explicit unknown values."""
    root = Path(workspace_root)
    try:
        commit = subprocess.run(
            ['git', 'rev-parse', 'HEAD'],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
            timeout=3.0,
        ).stdout.strip()
        dirty = bool(subprocess.run(
            ['git', 'status', '--porcelain'],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
            timeout=3.0,
        ).stdout.strip())
        return commit, dirty
    except (OSError, subprocess.SubprocessError):
        return 'unknown', False


def build_snapshot(
    software_version,
    workspace_root,
    run_mode,
    profile_name,
    profile_metadata,
    map_id,
    map_checksum,
    config_paths,
    reason,
    environment=None,
):
    """Build a canonical snapshot dictionary and its content checksum."""
    commit, dirty = git_identity(workspace_root)
    source_environment = os.environ if environment is None else environment
    files = []
    for item in sorted({str(Path(path).resolve()) for path in config_paths if path}):
        path = Path(item)
        files.append({
            'path': item,
            'exists': path.is_file(),
            'sha256': sha256_file(path) if path.is_file() else '',
        })
    snapshot = {
        'schema_version': SCHEMA_VERSION,
        'captured_at': datetime.now().astimezone().isoformat(),
        'reason': str(reason or 'manual'),
        'software': {
            'version': str(software_version),
            'git_commit': commit,
            'git_dirty': dirty,
        },
        'runtime': {
            'mode': str(run_mode),
            'profile_name': str(profile_name),
            'environment': {
                key: str(source_environment[key])
                for key in ENVIRONMENT_ALLOWLIST
                if key in source_environment
            },
        },
        'hardware': redact_metadata(profile_metadata),
        'map': {'id': str(map_id), 'sha256': str(map_checksum)},
        'configuration_files': files,
    }
    canonical = json.dumps(
        snapshot, ensure_ascii=False, sort_keys=True, separators=(',', ':')
    ).encode('utf-8')
    checksum = hashlib.sha256(canonical).hexdigest()
    snapshot_id = f'CFG-{checksum[:12].upper()}'
    snapshot['snapshot_id'] = snapshot_id
    snapshot['configuration_checksum'] = checksum
    return snapshot


def redact_metadata(metadata):
    """Redact identifiers and any key that could contain a secret."""
    result = {}
    for key, value in dict(metadata or {}).items():
        normalized = str(key).lower()
        if any(token in normalized for token in (
            'password', 'secret', 'token', 'credential', 'serial'
        )):
            result[str(key)] = 'REDACTED'
        else:
            result[str(key)] = value
    return result


def write_snapshot(snapshot, output_directory):
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    path = output / f"{snapshot['snapshot_id']}.json"
    path.write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=2, sort_keys=True)
        + '\n',
        encoding='utf-8',
    )
    return str(path)

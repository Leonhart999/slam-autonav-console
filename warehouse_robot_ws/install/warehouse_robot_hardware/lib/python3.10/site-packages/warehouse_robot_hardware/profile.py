"""ROS-independent runtime profile parsing and validation."""

from dataclasses import dataclass
from pathlib import Path

import yaml


SUPPORTED_MODES = ('sil', 'gazebo', 'hardware')
REQUIRED_INPUTS = ('scan', 'odom', 'battery', 'emergency_stop', 'bumper')


@dataclass(frozen=True)
class TopicRequirement:
    """One required input contract."""

    key: str
    topic: str
    message_type: str
    timeout_sec: float


@dataclass(frozen=True)
class HardwareProfile:
    """Validated runtime profile used by launch and health monitoring."""

    schema_version: str
    profile_name: str
    mode: str
    available: bool
    capabilities: tuple
    requirements: tuple
    metadata: dict
    source_path: str


def load_profile(path):
    """Load and validate a hardware profile YAML file."""
    source = Path(path)
    if not source.is_file():
        raise ValueError(f'profile does not exist: {source}')
    try:
        data = yaml.safe_load(source.read_text(encoding='utf-8'))
    except yaml.YAMLError as error:
        raise ValueError(f'invalid profile YAML: {error}') from error
    if not isinstance(data, dict):
        raise ValueError('profile root must be a mapping')

    schema_version = _required_text(data, 'schema_version')
    profile_name = _required_text(data, 'profile_name')
    mode = _required_text(data, 'mode')
    if mode not in SUPPORTED_MODES:
        raise ValueError(
            f'unsupported mode {mode}; allowed: {", ".join(SUPPORTED_MODES)}'
        )
    available = data.get('available')
    if not isinstance(available, bool):
        raise ValueError('available must be boolean')

    capabilities = data.get('capabilities')
    if not isinstance(capabilities, list) or not capabilities:
        raise ValueError('capabilities must be a non-empty list')
    capabilities = tuple(_non_empty_text(item, 'capability') for item in capabilities)
    if len(set(capabilities)) != len(capabilities):
        raise ValueError('capabilities must not contain duplicates')

    topics = data.get('topics')
    if not isinstance(topics, dict):
        raise ValueError('topics must be a mapping')
    missing = [name for name in REQUIRED_INPUTS if name not in topics]
    if missing:
        raise ValueError('missing topic requirements: ' + ', '.join(missing))
    requirements = []
    for key in REQUIRED_INPUTS:
        item = topics[key]
        if not isinstance(item, dict):
            raise ValueError(f'topics.{key} must be a mapping')
        timeout = float(item.get('timeout_sec', 0.0))
        if timeout <= 0.0:
            raise ValueError(f'topics.{key}.timeout_sec must be positive')
        topic = _required_text(item, 'topic', prefix=f'topics.{key}.')
        if not topic.startswith('/'):
            raise ValueError(f'topics.{key}.topic must be absolute')
        requirements.append(
            TopicRequirement(
                key=key,
                topic=topic,
                message_type=_required_text(
                    item, 'type', prefix=f'topics.{key}.'
                ),
                timeout_sec=timeout,
            )
        )

    metadata = data.get('hardware', {})
    if not isinstance(metadata, dict):
        raise ValueError('hardware must be a mapping')
    return HardwareProfile(
        schema_version=schema_version,
        profile_name=profile_name,
        mode=mode,
        available=available,
        capabilities=capabilities,
        requirements=tuple(requirements),
        metadata=dict(metadata),
        source_path=str(source.resolve()),
    )


def _required_text(mapping, key, prefix=''):
    if key not in mapping:
        raise ValueError(f'missing required field: {prefix}{key}')
    return _non_empty_text(mapping[key], f'{prefix}{key}')


def _non_empty_text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{label} must be non-empty text')
    return value.strip()

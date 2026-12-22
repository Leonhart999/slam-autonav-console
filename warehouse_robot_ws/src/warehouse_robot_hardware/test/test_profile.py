from pathlib import Path

import pytest

from warehouse_robot_hardware.profile import load_profile


PROFILE_DIR = Path(__file__).parents[1] / 'config' / 'profiles'


@pytest.mark.parametrize(
    'name,mode,available',
    [
        ('sil.yaml', 'sil', True),
        ('gazebo.yaml', 'gazebo', False),
        ('hardware_reference.yaml', 'hardware', False),
    ],
)
def test_profiles_are_valid(name, mode, available):
    profile = load_profile(PROFILE_DIR / name)
    assert profile.mode == mode
    assert profile.available is available
    assert len(profile.requirements) == 5


def test_missing_profile_rejected(tmp_path):
    with pytest.raises(ValueError, match='does not exist'):
        load_profile(tmp_path / 'missing.yaml')


def test_invalid_mode_rejected(tmp_path):
    profile = tmp_path / 'invalid.yaml'
    profile.write_text(
        """schema_version: '1.0'
profile_name: invalid
mode: flying
available: true
capabilities: [drive]
topics: {}
""",
        encoding='utf-8',
    )
    with pytest.raises(ValueError, match='unsupported mode'):
        load_profile(profile)


def test_missing_required_topic_rejected(tmp_path):
    source = (PROFILE_DIR / 'sil.yaml').read_text(encoding='utf-8')
    profile = tmp_path / 'missing_topic.yaml'
    profile.write_text(source.replace('  bumper:', '  removed_bumper:'), encoding='utf-8')
    with pytest.raises(ValueError, match='missing topic requirements'):
        load_profile(profile)

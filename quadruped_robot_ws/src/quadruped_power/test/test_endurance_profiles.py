from pathlib import Path

import yaml

from quadruped_power.endurance import EnduranceProfile, validate_endurance_profile


ROOT = Path(__file__).resolve().parents[1]


def test_all_seven_endurance_profiles_are_valid_and_dynamic():
    paths = sorted((ROOT / "config" / "endurance").glob("*.yaml"))
    assert len(paths) == 7
    for path in paths:
        parameters = yaml.safe_load(path.read_text(encoding="utf-8"))[
            "quadruped_power"
        ]["ros__parameters"]
        assert parameters.pop("dynamic_mode") is True
        profile = EnduranceProfile(**parameters)
        assert validate_endurance_profile(profile)[0], path.name


def test_endurance_launch_exposes_profile_and_visual_environment():
    launch = (ROOT / "launch" / "endurance.launch.py").read_text(encoding="utf-8")
    assert 'DeclareLaunchArgument("profile"' in launch
    assert "quadruped_gazebo.launch.py" in launch
    assert "endurance_profile" in launch
    for profile in (
        "standard_walk", "flat_trot", "standby", "high_load_trot",
        "slope_walk", "cold_battery", "aged_battery",
    ):
        assert profile in launch

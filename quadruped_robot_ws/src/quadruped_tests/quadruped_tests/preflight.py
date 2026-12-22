"""Check that the complete 0.8.0 installation and scenarios are available."""

from pathlib import Path

from ament_index_python.packages import PackageNotFoundError, get_package_share_directory


PACKAGES = (
    "quadruped_interfaces", "quadruped_description", "quadruped_simulation",
    "quadruped_control", "quadruped_gait", "quadruped_state_estimation",
    "quadruped_safety", "quadruped_fault_injection", "quadruped_bringup",
    "quadruped_gazebo", "quadruped_perception", "quadruped_tests",
    "quadruped_actuator",
    "quadruped_power", "quadruped_communication",
    "quadruped_hmi", "quadruped_reliability", "quadruped_sensor_health",
)


def check_installation():
    errors = []
    for package in PACKAGES:
        try:
            get_package_share_directory(package)
        except PackageNotFoundError:
            errors.append(f"package not installed: {package}")
    try:
        scenario_dir = Path(get_package_share_directory("quadruped_tests")) / "scenarios"
        count = len(list(scenario_dir.glob("*.yaml")))
        if count != 127:
            errors.append(f"expected 127 installed scenarios, found {count}")
    except PackageNotFoundError:
        pass
    return errors


def main():
    errors = check_installation()
    if errors:
        print("preflight failed:")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)
    print("preflight passed: 18 packages and 127 scenarios available")

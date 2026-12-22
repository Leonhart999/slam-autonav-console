from glob import glob
import os

from setuptools import find_packages, setup

package_name = "quadruped_power"
setup(
    name=package_name,
    version="0.8.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        (os.path.join("share", package_name, "launch"), glob("launch/*.launch.py")),
        (
            os.path.join("share", package_name, "config", "endurance"),
            glob("config/endurance/*.yaml"),
        ),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="凡猫测试学院",
    maintainer_email="course@example.com",
    description="Deterministic battery, endurance, and BMS protection model.",
    license="Apache-2.0",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "power_node = quadruped_power.power_node:main",
            "energy_visualization = quadruped_power.energy_visualization:main",
            "endurance_mission = quadruped_power.endurance_mission:main",
        ]
    },
)

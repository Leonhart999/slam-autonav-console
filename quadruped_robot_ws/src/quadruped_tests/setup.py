from glob import glob
import os

from setuptools import find_packages, setup

package_name = "quadruped_tests"
setup(
    name=package_name,
    version="0.8.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        (os.path.join("share", package_name, "scenarios"), glob("../../scenarios/*.yaml")),
    ],
    install_requires=["setuptools", "PyYAML"],
    zip_safe=True,
    maintainer="凡猫测试学院",
    maintainer_email="course@example.com",
    description="Scenario execution and evidence reporting for quadruped 0.8.0.",
    license="Apache-2.0",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "preflight = quadruped_tests.preflight:main",
            "scenario_runner = quadruped_tests.scenario_runner:main",
        ]
    },
)

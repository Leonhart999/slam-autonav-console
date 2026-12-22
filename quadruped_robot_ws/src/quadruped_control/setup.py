from setuptools import find_packages, setup

package_name = "quadruped_control"
setup(
    name=package_name,
    version="0.8.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="凡猫测试学院",
    maintainer_email="course@example.com",
    description="State machine, motion command, and control diagnostics for quadruped 0.8.0.",
    license="Apache-2.0",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "control_node = quadruped_control.control_node:main",
            "diagnostics_node = quadruped_control.diagnostics_node:main",
        ]
    },
)

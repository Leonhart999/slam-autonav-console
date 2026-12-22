from setuptools import find_packages, setup

package_name = "quadruped_actuator"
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
    description="Deterministic actuator health and protection model.",
    license="Apache-2.0",
    tests_require=["pytest"],
    entry_points={"console_scripts": ["actuator_node = quadruped_actuator.actuator_node:main"]},
)

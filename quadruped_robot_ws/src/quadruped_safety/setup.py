from setuptools import find_packages, setup

package_name = "quadruped_safety"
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
    description="Latched quadruped safety command gate.",
    license="Apache-2.0",
    tests_require=["pytest"],
    entry_points={"console_scripts": ["safety_node = quadruped_safety.safety_node:main"]},
)

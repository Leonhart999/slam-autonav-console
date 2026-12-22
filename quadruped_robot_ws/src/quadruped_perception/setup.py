from setuptools import find_packages, setup


package_name = "quadruped_perception"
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
    description="Deterministic perception and foothold planning for quadruped 0.8.0.",
    license="Apache-2.0",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "perception_node = quadruped_perception.perception_node:main",
        ]
    },
)

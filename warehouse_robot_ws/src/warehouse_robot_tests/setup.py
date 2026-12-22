import os
from glob import glob

from setuptools import find_packages, setup


package_name = 'warehouse_robot_tests'


setup(
    name=package_name,
    version='0.5.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'scenarios'), glob('../../scenarios/*.yaml')),
        (
            os.path.join('share', package_name, 'launch_test'),
            glob('launch_test/*.py'),
        ),
    ],
    install_requires=['setuptools'],
    tests_require=['pytest'],
    zip_safe=True,
    maintainer='凡猫测试学院',
    maintainer_email='course@example.com',
    description='Warehouse scenario automation and evidence reports.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'scenario_runner = warehouse_robot_tests.scenario_runner:main',
            'run_scenario = warehouse_robot_tests.scenario_cli:main',
            'run_scenario_suite = warehouse_robot_tests.scenario_suite_cli:main',
        ],
    },
)

import os
from glob import glob

from setuptools import find_packages, setup


package_name = 'warehouse_robot_hardware'


setup(
    name=package_name,
    version='0.5.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name],
        ),
        ('share/' + package_name, ['package.xml']),
        (
            os.path.join('share', package_name, 'config', 'profiles'),
            glob('config/profiles/*.yaml'),
        ),
    ],
    install_requires=['setuptools'],
    tests_require=['pytest'],
    zip_safe=True,
    maintainer='凡猫测试学院',
    maintainer_email='course@example.com',
    description='Runtime profiles and hardware health for warehouse training.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'hardware_status_node = '
            'warehouse_robot_hardware.hardware_status_node:main',
            'validate_hardware_profile = '
            'warehouse_robot_hardware.profile_cli:main',
        ],
    },
)

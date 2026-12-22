import os
from glob import glob

from setuptools import find_packages, setup


package_name = 'warehouse_robot_bringup'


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
            os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py'),
        ),
        (
            os.path.join('share', package_name, 'config'),
            glob('config/*.yaml'),
        ),
        (
            os.path.join('share', package_name, 'maps', 'warehouse_v2'),
            glob('maps/warehouse_v2/*'),
        ),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='凡猫测试学院',
    maintainer_email='course@example.com',
    description='Bringup and versioned maps for the warehouse robot.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'lifecycle_orchestrator = '
            'warehouse_robot_bringup.lifecycle_orchestrator:main',
        ],
    },
)

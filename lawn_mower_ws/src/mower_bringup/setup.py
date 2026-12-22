import os
from glob import glob

from setuptools import find_packages, setup


package_name = 'mower_bringup'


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
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='凡猫测试学院',
    maintainer_email='course@example.com',
    description='Launch and configuration for the smart mower.',
    license='Apache-2.0',
)

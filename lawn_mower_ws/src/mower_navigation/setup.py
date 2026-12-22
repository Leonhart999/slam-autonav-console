import os
from glob import glob

from setuptools import find_packages, setup


package_name = 'mower_navigation'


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
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    tests_require=['pytest'],
    zip_safe=True,
    maintainer='凡猫测试学院',
    maintainer_email='course@example.com',
    description='Nav2 integration and dynamic obstacles for the mower.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'navigation_world_node = '
            'mower_navigation.navigation_node:main',
        ],
    },
)

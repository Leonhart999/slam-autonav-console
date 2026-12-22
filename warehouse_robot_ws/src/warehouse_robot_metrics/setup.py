import os
from glob import glob

from setuptools import find_packages, setup


package_name = 'warehouse_robot_metrics'


setup(
    name=package_name,
    version='0.5.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (
            os.path.join('share', package_name, 'training', 'experiments'),
            glob('../../training/experiments/*.yaml'),
        ),
        (
            os.path.join('share', package_name, 'training'),
            glob('../../training/*.yaml'),
        ),
    ],
    install_requires=['setuptools'],
    tests_require=['pytest'],
    zip_safe=True,
    maintainer='凡猫测试学院',
    maintainer_email='course@example.com',
    description='Warehouse mission metrics and report export.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'metrics_node = warehouse_robot_metrics.metrics_node:main',
            'training_node = warehouse_robot_metrics.training_node:main',
            'training_control = warehouse_robot_metrics.training_cli:main',
        ],
    },
)

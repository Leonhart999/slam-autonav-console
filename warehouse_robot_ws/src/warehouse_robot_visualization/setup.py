from glob import glob
import os

from setuptools import find_packages, setup


package_name = 'warehouse_robot_visualization'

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
            os.path.join('share', package_name, 'rviz'),
            glob('rviz/*.rviz'),
        ),
        (
            os.path.join('share', package_name, 'assets', 'branding'),
            ['assets/branding/company_logo_transparent.png'],
        ),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='凡猫测试学院',
    maintainer_email='course@example.com',
    description='RViz visualization and operator panel for the course robot.',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'operator_panel = warehouse_robot_visualization.operator_panel:main',
            'warehouse_visualizer = warehouse_robot_visualization.warehouse_visualizer:main',
        ],
    },
)

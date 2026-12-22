from setuptools import find_packages
from setuptools import setup

setup(
    name='warehouse_robot_interfaces',
    version='0.5.0',
    packages=find_packages(
        include=('warehouse_robot_interfaces', 'warehouse_robot_interfaces.*')),
)

import os
from glob import glob

from setuptools import find_packages, setup


package_name = 'mower_voice'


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
            os.path.join('share', package_name, 'assets', 'zh-CN'),
            glob('assets/zh-CN/*.wav'),
        ),
    ],
    install_requires=['setuptools'],
    tests_require=['pytest'],
    zip_safe=True,
    maintainer='凡猫测试学院',
    maintainer_email='course@example.com',
    description='Offline voice announcements for the smart mower.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'voice_node = mower_voice.voice_node:main',
        ],
    },
)

from pathlib import Path
from setuptools import setup

data = [('share/ament_index/resource_index/packages', ['resource/fanmao_device']),
        ('share/fanmao_device', ['package.xml'])]

setup(name='fanmao_device', version='0.3.0', packages=['fanmao_device'], data_files=data,
      install_requires=['setuptools'], tests_require=['pytest'], zip_safe=False,
      maintainer='fanmao', maintainer_email='fanmao@example.invalid',
      description='Fanmao robot runtime', license='UNLICENSED',
      entry_points={'console_scripts': ['bridge = fanmao_device.bridge:main', 'tcp_to_pty = fanmao_device.tcp_to_pty:main', 'scan_distances = fanmao_device.scan_distances:main']})

from pathlib import Path
from setuptools import setup

data = [('share/ament_index/resource_index/packages', ['resource/fanmao_camera']),
        ('share/fanmao_camera', ['package.xml'])]

setup(name='fanmao_camera', version='0.3.0', packages=['fanmao_camera'], data_files=data,
      install_requires=['setuptools'], zip_safe=False,
      maintainer='fanmao', maintainer_email='fanmao@example.invalid',
      description='Fanmao robot runtime', license='UNLICENSED',
      entry_points={'console_scripts': ['camera = fanmao_camera.node:main']})

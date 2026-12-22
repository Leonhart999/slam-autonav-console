from pathlib import Path
from setuptools import setup

data = [('share/ament_index/resource_index/packages', ['resource/fanmao_inspection']),
        ('share/fanmao_inspection', ['package.xml'])]

setup(name='fanmao_inspection', version='0.3.0', packages=['fanmao_inspection'], data_files=data,
      install_requires=['setuptools'], zip_safe=False,
      maintainer='fanmao', maintainer_email='fanmao@example.invalid',
      description='Fanmao robot runtime', license='UNLICENSED',
      entry_points={'console_scripts': ['upload = fanmao_inspection.upload:main']})

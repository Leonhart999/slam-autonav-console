from pathlib import Path
from setuptools import setup

data = [('share/ament_index/resource_index/packages', ['resource/fanmao_navigation']),
        ('share/fanmao_navigation', ['package.xml'])]

setup(name='fanmao_navigation', version='0.3.0', packages=['fanmao_navigation'], data_files=data,
      install_requires=['setuptools'], tests_require=['pytest'], zip_safe=False,
      maintainer='fanmao', maintainer_email='fanmao@example.invalid',
      description='Fanmao robot runtime', license='UNLICENSED',
      entry_points={'console_scripts': ['regions = fanmao_navigation.regions:main', 'region_store = fanmao_navigation.region_store:main', 'velocity_guard = fanmao_navigation.velocity_guard:main', 'scan_ready = fanmao_navigation.scan_ready:main', 'activate = fanmao_navigation.activate:main', 'preflight = fanmao_navigation.preflight:main', 'relocalize = fanmao_navigation.relocalize:main', 'origin = fanmao_navigation.origin:main']})

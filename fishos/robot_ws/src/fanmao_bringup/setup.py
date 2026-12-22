from pathlib import Path
import os
from setuptools import setup

data = [('share/ament_index/resource_index/packages', ['resource/fanmao_bringup']),
        ('share/fanmao_bringup', ['package.xml'])]

for folder in ('launch', 'config'):
    for file in sorted(Path(folder).rglob('*')):
        if file.is_file():
            data.append(('share/fanmao_bringup/' + str(file.parent), [str(file)]))

# Include compatibility launch resources without depending on the original checkout.
root = Path(__file__).resolve().parents[3]
for folder in ('scripts', 'config', 'tools'):
    for parent in sorted((root / folder).rglob('*')):
        if parent.is_dir() or '__pycache__' in parent.parts or parent.name.startswith('test'):
            continue
        if 'exact_goal_planner' in parent.parts:
            continue
        data.append(('share/fanmao_bringup/runtime/' + str(parent.parent.relative_to(root)), [os.path.relpath(parent, Path(__file__).resolve().parent)]))

setup(name='fanmao_bringup', version='0.3.0', packages=['fanmao_bringup'], data_files=data,
      install_requires=['setuptools'], tests_require=['pytest'], zip_safe=False,
      maintainer='fanmao', maintainer_email='fanmao@example.invalid',
      description='Fanmao robot runtime', license='UNLICENSED',
      entry_points={'console_scripts': ['backend = fanmao_bringup.supervisor:main']})

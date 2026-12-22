"""Compatibility launch entry; canonical launch lives in fanmao_bringup."""
from pathlib import Path
import runpy
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from source_paths import activate
activate(Path(__file__).resolve().parents[2])
from fanmao_bringup.paths import resource_path
generate_launch_description = runpy.run_path(str(resource_path('launch/localization.launch.py')))['generate_launch_description']

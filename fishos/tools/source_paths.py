"""Source-checkout bootstrap for legacy entry points (installed packages use ament)."""
from pathlib import Path
import sys


def activate(root):
    # Legacy callers also imported geometry helpers by their former bare names.
    sys.path.insert(0, str(Path(root) / 'scripts/navigation'))
    source = Path(root) / 'robot_ws' / 'src'
    if source.is_dir():
        for package in sorted(source.iterdir()):
            if (package / package.name / '__init__.py').is_file():
                sys.path.insert(0, str(package))

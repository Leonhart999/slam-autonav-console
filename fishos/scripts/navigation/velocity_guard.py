"""Compatibility entry point; implementation lives in fanmao_navigation.velocity_guard."""
import importlib
from pathlib import Path
import sys
_root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_root / 'tools'))
from source_paths import activate
activate(_root)
_module = importlib.import_module('fanmao_navigation.velocity_guard')
if __name__ == '__main__':
    _module.main()
else:
    sys.modules[__name__] = _module

"""The installer reuses a frontend only while its build inputs match."""
import os
from pathlib import Path
import subprocess
import sys


STAMP = Path(__file__).resolve().parents[1] / 'install' / 'web_build_stamp.py'


def test_frontend_build_stamp_tracks_inputs_but_not_generated_output(tmp_path):
    web = tmp_path / 'web'
    source = web / 'src'
    public = web / 'public'
    output = web / 'dist'
    for directory in (source, public, output):
        directory.mkdir(parents=True)
    for name in ('index.html', 'package.json', 'package-lock.json', 'vite.config.ts',
                 'tsconfig.json', 'tsconfig.app.json', 'tsconfig.node.json'):
        (web / name).write_text(name, encoding='utf-8')
    view = source / 'App.vue'
    view.write_text('first', encoding='utf-8')
    env = {key: value for key, value in os.environ.items() if not key.startswith('VITE_')}

    def stamp(version='v24.22.2', **extra_env):
        return subprocess.check_output([sys.executable, str(STAMP), str(web), version],
                                       env={**env, **extra_env}, text=True).strip()

    original = stamp()
    (source / 'element-plus.d.ts').write_text('Generated', encoding='utf-8')
    (output / 'index.html').write_text('Initial build', encoding='utf-8')
    assert stamp() == original
    assert stamp('v25.0.0') != original
    assert stamp(VITE_TEST_OPTION='true') != original
    (web / '.env.production').write_text('VITE_COLOR=blue', encoding='utf-8')
    assert stamp() != original
    (web / '.env.production').unlink()
    assert stamp() == original
    view.write_text('other', encoding='utf-8')
    assert stamp() != original
    view.write_text('first', encoding='utf-8')
    (web / 'package-lock.json').write_text('changed lock', encoding='utf-8')
    assert stamp() != original

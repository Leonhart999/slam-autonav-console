"""Fingerprint the production frontend's inputs before reusing web/dist."""
import hashlib
import os
from pathlib import Path
import sys


ROOT_FILES = ('index.html', 'package.json', 'package-lock.json', 'vite.config.ts',
              'tsconfig.json', 'tsconfig.app.json', 'tsconfig.node.json')
SOURCE_DIRS = ('src', 'public')


def build_stamp(web, node_version):
    web = Path(web)
    files = [web / name for name in ROOT_FILES]
    for directory in SOURCE_DIRS:
        files.extend(p for p in (web / directory).rglob('*') if p.is_file())
    # Vite loads environment files for the default production build. The generated
    # Element Plus declaration is excluded because the build can rewrite it.
    files.extend(p for p in web.glob('.env*') if p.is_file())
    digest = hashlib.sha256()
    digest.update(f'frontend-v1\0{node_version}\0'.encode())
    for key, value in sorted(os.environ.items()):
        if key.startswith('VITE_'):
            digest.update(f'{key}={value}\0'.encode())
    for path in sorted(files):
        name = path.relative_to(web).as_posix()
        if name == 'src/element-plus.d.ts':
            continue
        digest.update(name.encode() + b'\0' + hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


if __name__ == '__main__':
    print(build_stamp(*sys.argv[1:]))

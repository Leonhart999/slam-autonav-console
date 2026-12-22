#!/usr/bin/env python3
"""Check that every mower ROS package uses the workspace VERSION value."""

from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
SEMVER_PATTERN = re.compile(
    r'(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)'
)
SETUP_PATTERN = re.compile(r"\bversion\s*=\s*['\"]([^'\"]+)['\"]")


def main():
    expected = (ROOT / 'VERSION').read_text(encoding='utf-8').strip()
    errors = []
    checked = []

    if SEMVER_PATTERN.fullmatch(expected) is None:
        errors.append(f'VERSION is not MAJOR.MINOR.PATCH: {expected!r}')

    for manifest in sorted((ROOT / 'src').glob('*/package.xml')):
        actual = ET.parse(manifest).getroot().findtext('version', '').strip()
        checked.append(manifest.relative_to(ROOT))
        if actual != expected:
            errors.append(
                f'{manifest.relative_to(ROOT)}: {actual!r} != {expected!r}'
            )

    for setup_file in sorted((ROOT / 'src').glob('*/setup.py')):
        match = SETUP_PATTERN.search(
            setup_file.read_text(encoding='utf-8')
        )
        checked.append(setup_file.relative_to(ROOT))
        actual = match.group(1) if match else '<missing literal version>'
        if actual != expected:
            errors.append(
                f'{setup_file.relative_to(ROOT)}: {actual!r} != {expected!r}'
            )

    if not checked:
        errors.append('no ROS package version files found')

    if errors:
        for error in errors:
            print(f'ERROR: {error}', file=sys.stderr)
        return 1

    print(f'Version {expected} is consistent across {len(checked)} files.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

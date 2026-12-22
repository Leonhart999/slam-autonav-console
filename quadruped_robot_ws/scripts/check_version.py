#!/usr/bin/env python3
"""Ensure every package and the workspace advertise the same release version."""

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
EXPECTED = (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def main():
    errors = []
    package_files = sorted((ROOT / "src").glob("*/package.xml"))
    for package_xml in package_files:
        text = package_xml.read_text(encoding="utf-8")
        match = re.search(r"<version>([^<]+)</version>", text)
        actual = match.group(1) if match else None
        if actual != EXPECTED:
            errors.append(f"{package_xml.parent.name}: package.xml={actual}")
    for setup_py in sorted((ROOT / "src").glob("*/setup.py")):
        text = setup_py.read_text(encoding="utf-8")
        match = re.search(r'version="([^"]+)"', text)
        actual = match.group(1) if match else None
        if actual != EXPECTED:
            errors.append(f"{setup_py.parent.name}: setup.py={actual}")
    if errors:
        print(f"version check failed; expected {EXPECTED}")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)
    print(f"version check passed: {EXPECTED} across {len(package_files)} packages")


if __name__ == "__main__":
    main()

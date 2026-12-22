#!/usr/bin/env bash
# Build, verify and package locally. Does not install, push or publish a release.
set -eo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
bash "$root/tools/build-robot.sh"
bash "$root/tools/check-migration.sh"
cd "$root/desktop_app"
npm run package:deb
npm run test:package

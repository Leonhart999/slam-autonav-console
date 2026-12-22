#!/usr/bin/env bash
# Compatibility entry point for existing installed clients and instructions.
set -eo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
exec bash "$root/tools/build-interfaces.sh" "$@"

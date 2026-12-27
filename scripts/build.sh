#!/usr/bin/env bash
# Builds the source distribution and the wheel into dist/.
#
# Usage: scripts/build.sh
#
# The build tool is installed into .venv/ so the system Python is left alone.
# Old files in dist/ and build/ are removed first, so dist/ only holds the new build.

set -euo pipefail

cd "$(dirname "$0")/.."

if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
fi
.venv/bin/python -m pip install --quiet --upgrade build

rm -rf dist build
.venv/bin/python -m build

echo
echo "Built into dist/:"
ls -1 dist/

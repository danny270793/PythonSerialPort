#!/usr/bin/env bash
# Runs the unit tests from the repository root.
#
# Usage: scripts/test.sh
#
# The tests need pyserial, so the script uses .venv/, which it creates the first time.
# The system Python is left alone. The tests use a fake port, so no device is needed.

set -euo pipefail

cd "$(dirname "$0")/.."

if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
fi
.venv/bin/python -m pip install --quiet pyserial

.venv/bin/python -m unittest discover -s tests -v

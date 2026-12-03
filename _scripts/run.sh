#!/usr/bin/env bash
# Run generate.py inside the virtual environment, from the repository root (input/ and output/
# are resolved relative to it). All arguments are passed through, e.g. `_scripts/run.sh Quenya --neo`.

set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/lib/shared.sh"

ensure_venv
cd "$ROOT_DIR"
exec "$VENV_PYTHON" generate.py "$@"

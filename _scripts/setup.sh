#!/usr/bin/env bash
# Create the virtual environment (if needed) and install eldamo-to-anki with dev dependencies.

set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/lib/shared.sh"

create_venv
install_deps

echo "Setup complete. Generate a word list with _scripts/run.sh <language>"

#!/usr/bin/env bash
# Regenerate every word list in output/. Extra arguments are passed to each generate.py call,
# e.g. `_scripts/generate_all.sh --verbose`.

set -euo pipefail

run="$(dirname "${BASH_SOURCE[0]}")/run.sh"

lists=(
    "Adunaic"
    "Black-Speech"
    "Early-Noldorin"
    "Early-Quenya"
    "Gnomish"
    "Khuzdul"
    "Noldorin"
    "Primitive"
    "Primitive --neo"
    "Middle-Quenya"
    "Quenya"
    "Quenya --neo"
    "Sindarin"
    "Sindarin --neo"
    "Telerin"
)

first=true
for list in "${lists[@]}"; do
    [[ "$first" == true ]] || echo
    first=false
    # shellcheck disable=SC2086 # word splitting separates the language from its flags
    "$run" $list "$@"
done

# Bring the Anki exports of the maintained lists in line with the new word lists.
echo
source "$(dirname "${BASH_SOURCE[0]}")/lib/shared.sh"
ensure_venv
cd "$ROOT_DIR"
"$VENV_PYTHON" update_anki_exports.py

# Keep the card counts in the README in line with the new word lists.
echo
"$VENV_PYTHON" update_readme_counts.py

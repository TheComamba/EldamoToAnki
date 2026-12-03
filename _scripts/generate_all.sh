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

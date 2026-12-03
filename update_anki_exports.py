"""Brings the Anki exports in anki_exports/ in line with the word lists in output/.

Notes keep their GUID wherever an old note can be matched to a new card, so that importing the
export into Anki updates the existing notes instead of replacing them. Notes that no longer
have a counterpart are kept and tagged as deprecated, so users can find and suspend them.

Usage: python3 update_anki_exports.py [list name ...]
Without arguments, all maintained lists are updated.
"""

import os
import sys

from eldamo_to_anki.anki_export import (
    DEFAULT_PREAMBLE,
    DEPRECATED_TAG,
    read_export,
    read_output,
    write_export,
)
from eldamo_to_anki.matching import sync_notes

MAINTAINED_LISTS = ["Neo-Quenya", "Neo-Sindarin"]
OUTPUT_DIR = "output"
EXPORT_DIR = "anki_exports"


def describe(note):
    return f"{note.front} | {note.back}"


def print_report(report):
    for kind, old, new in report.changed:
        print(f"  changed ({kind}): {describe(old)}")
        print(f"                 -> {describe(new)}")
    for note in report.added:
        print(f"  added: {describe(note)}")
    for note in report.revived:
        print(f"  revived: {describe(note)}")
    for note in report.deprecated:
        print(f"  deprecated: {describe(note)}")
    print(
        f"  {len(report.changed)} changed, {len(report.added)} added, "
        f"{len(report.revived)} revived, {len(report.deprecated)} newly deprecated."
    )


def update_export(list_name):
    output_path = os.path.join(OUTPUT_DIR, list_name + ".txt")
    export_path = os.path.join(EXPORT_DIR, list_name + ".txt")
    if not os.path.exists(output_path):
        print(f"{output_path} was not found. Run generate.py first.")
        return False

    preamble, old_notes = DEFAULT_PREAMBLE, []
    if os.path.exists(export_path):
        preamble, old_notes = read_export(export_path)

    new_cards = read_output(output_path)
    notes, report = sync_notes(old_notes, new_cards, list_name)
    write_export(export_path, preamble, notes)

    print(f"Updated {export_path}:")
    if report.is_empty():
        print("  No changes.")
    else:
        print_report(report)
    deprecated_count = sum(1 for note in notes if DEPRECATED_TAG in note.tags)
    print(f"  {len(notes)} notes in total, {deprecated_count} of them tagged {DEPRECATED_TAG}.")
    return True


def main():
    list_names = sys.argv[1:] or MAINTAINED_LISTS
    success = all([update_export(list_name) for list_name in list_names])
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

"""Updates the number of cards per list in README.md to the word lists in output/.

Usage: python3 update_readme_counts.py
"""

import os
import sys

from eldamo_to_anki.readme_counts import LIST_ENTRY, count_cards, update_counts

README = "README.md"
OUTPUT_DIR = "output"


def main():
    with open(README, encoding="utf-8") as file:
        readme = file.read()

    counts = {}
    for match in LIST_ENTRY.finditer(readme):
        path = os.path.join(OUTPUT_DIR, match["file"])
        if not os.path.exists(path):
            print(f"{path} is listed in {README} but was not found. Run generate.py first.")
            sys.exit(1)
        counts[match["file"]] = count_cards(path)

    updated = update_counts(readme, counts)
    if updated == readme:
        print(f"Card counts in {README} are up to date.")
        return
    with open(README, "w", encoding="utf-8") as file:
        file.write(updated)
    print(f"Updated card counts in {README}:")
    for name, count in counts.items():
        print(f"  {name}: {count}")


if __name__ == "__main__":
    main()

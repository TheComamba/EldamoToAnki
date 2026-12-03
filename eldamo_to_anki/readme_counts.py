"""Keeps the card counts of the word lists in the README in line with the files in output/."""

import re

# Matches list entries such as
# "- [Quenya](https://github.com/.../output/Quenya.txt) (2212 cards)".
LIST_ENTRY = re.compile(
    r"^(?P<head>- \[[^\]]+\]\([^)]*/output/(?P<file>[^/)]+\.txt)\)) \((?:ca\. )?\d+ \w+\)$",
    re.MULTILINE,
)


def count_cards(path):
    with open(path, encoding="utf-8") as file:
        return sum(1 for line in file if line.strip())


def update_counts(readme, counts):
    """Returns the README text with the card count of every listed file replaced.

    `counts` maps output file names (e.g. "Quenya.txt") to their number of cards. Raises a
    KeyError if the README lists a file that has no count.
    """

    def replace(match):
        return f"{match['head']} ({counts[match['file']]} cards)"

    return LIST_ENTRY.sub(replace, readme)

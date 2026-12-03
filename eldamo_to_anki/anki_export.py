"""Reading and writing Anki "Notes in Plain Text" exports with a GUID and a tags column."""

import hashlib
import string
from dataclasses import dataclass, field

DEPRECATED_TAG = "EldamoToAnki::deprecated"

DEFAULT_PREAMBLE = [
    "#separator:tab\n",
    "#html:true\n",
    "#guid column:1\n",
    "#tags column:4\n",
]

GUID_ALPHABET = string.ascii_letters + string.digits
GUID_LENGTH = 10


@dataclass
class Note:
    guid: str
    front: str
    back: str
    tags: list[str] = field(default_factory=list)

    @property
    def is_deprecated(self):
        return DEPRECATED_TAG in self.tags

    def set_deprecated(self, deprecated):
        if deprecated and not self.is_deprecated:
            self.tags.append(DEPRECATED_TAG)
        elif not deprecated:
            self.tags = [tag for tag in self.tags if tag != DEPRECATED_TAG]


def read_export(path):
    """Returns the preamble lines and the notes of an Anki export file.

    The GUID is kept exactly as written, including any quotes Anki put around it.
    """
    preamble = []
    notes = []
    with open(path, encoding="utf-8") as file:
        for line in file:
            line = line.rstrip("\n")
            if line.startswith("#"):
                preamble.append(line + "\n")
                continue
            if not line:
                continue
            columns = line.split("\t")
            guid, front, back = columns[0], columns[1], columns[2]
            tags = columns[3].split() if len(columns) > 3 else []
            notes.append(Note(guid, front, back, tags))
    return preamble, notes


def write_export(path, preamble, notes):
    with open(path, "w", encoding="utf-8") as file:
        for line in preamble:
            file.write(line)
        for note in notes:
            file.write(f"{note.guid}\t{note.front}\t{note.back}\t{' '.join(note.tags)}\n")


def read_output(path):
    """Returns the (front, back) pairs of a generated word list."""
    cards = []
    with open(path, encoding="utf-8") as file:
        for line in file:
            line = line.rstrip("\n")
            if line:
                front, back = line.split("|")
                cards.append((front, back))
    return cards


def make_guid(seed, taken):
    """Derives a GUID from the seed, so that the same input always gives the same GUID.

    The alphabet contains no characters that Anki would need to quote.
    """
    attempt = 0
    while True:
        digest = hashlib.sha256(f"EldamoToAnki|{seed}|{attempt}".encode()).digest()
        number = int.from_bytes(digest, "big")
        guid = ""
        for _ in range(GUID_LENGTH):
            number, index = divmod(number, len(GUID_ALPHABET))
            guid += GUID_ALPHABET[index]
        if guid not in taken:
            return guid
        attempt += 1

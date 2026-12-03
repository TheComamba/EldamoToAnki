"""Matching the notes of an Anki export to a freshly generated word list.

Every old note is paired with at most one new card and vice versa, so that as many notes as
possible keep their GUID, and with it the learning history of the user. Old notes without a
partner are not removed but tagged as deprecated; they can be revived by a later word list.
"""

import re
import unicodedata
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from functools import cache

from .anki_export import Note, make_guid
from .conversion import split_string_outside_parenthesis

TRAILING_PARENTHESIS = re.compile(r"^(.*\S) \(([^()]*)\)$")
IGNORED_CHARACTERS = re.compile(r"[*?\[\]]")
BRACKETED_ANNOTATION = re.compile(r"\[[^\]]*\]")
GLOSS_ANNOTATION = re.compile(r"\([^)]*\)|\[[^\]]*\]")
FORM_SIMILARITY_THRESHOLD = 0.85

EXACT = "exact"
SAME_FRONT = "same front"
SAME_BACK = "same back"
FUZZY = "fuzzy"


@dataclass(frozen=True)
class ParsedCard:
    forms: frozenset[str]
    glosses: frozenset[str]
    part_of_speech: str | None


def normalise(text, strip_diacritics=False):
    text = IGNORED_CHARACTERS.sub("", text.lower())
    if strip_diacritics:
        decomposed = unicodedata.normalize("NFD", text)
        text = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(text.split())


def split_trailing_parenthesis(text):
    match = TRAILING_PARENTHESIS.match(text)
    if match is None:
        return text, None
    return match.group(1), match.group(2)


@cache
def parse_card(front, back):
    tolkienian, _extra_info = split_trailing_parenthesis(front)
    tolkienian = BRACKETED_ANNOTATION.sub("", tolkienian)
    forms = {normalise(form, strip_diacritics=True) for form in tolkienian.split(";")}

    english, part_of_speech = split_trailing_parenthesis(back)
    glosses = set()
    for gloss in split_string_outside_parenthesis(english):
        gloss = normalise(GLOSS_ANNOTATION.sub("", gloss))
        gloss = gloss.removeprefix("to ")
        glosses.add(gloss)

    return ParsedCard(frozenset(forms - {""}), frozenset(glosses - {""}), part_of_speech)


def are_similar_forms(form1, form2):
    if form1 == form2:
        return True
    return SequenceMatcher(None, form1, form2).ratio() >= FORM_SIMILARITY_THRESHOLD


def count_shared_forms(forms1, forms2):
    return sum(1 for form1 in forms1 if any(are_similar_forms(form1, f2) for f2 in forms2))


def jaccard(shared, size1, size2):
    union = size1 + size2 - shared
    return shared / union if union > 0 else 0.0


def similarity(front1, back1, front2, back2):
    """Returns a similarity score, or None if the two cards are too different to be paired."""
    card1 = parse_card(front1, back1)
    card2 = parse_card(front2, back2)

    shared_forms = count_shared_forms(card1.forms, card2.forms)
    shared_forms = min(shared_forms, len(card1.forms), len(card2.forms))
    form_similarity = jaccard(shared_forms, len(card1.forms), len(card2.forms))
    shared_glosses = len(card1.glosses & card2.glosses)
    gloss_similarity = jaccard(shared_glosses, len(card1.glosses), len(card2.glosses))
    same_part_of_speech = (
        card1.part_of_speech is not None and card1.part_of_speech == card2.part_of_speech
    )

    score = 2 * form_similarity + gloss_similarity + 0.25 * same_part_of_speech
    # A similar spelling alone is too weak: closely related words often look alike.
    has_same_meaning = shared_forms > 0 and shared_glosses > 0
    has_same_spelling = bool(card1.forms & card2.forms) and same_part_of_speech
    return score if has_same_meaning or has_same_spelling else None


def pair_greedily(candidates, old_notes, kind, pairs, used_new):
    """Pairs the best-scoring candidates first. Live notes win over deprecated ones."""

    def priority(candidate):
        score, old_index, new_index = candidate
        return (-score, old_notes[old_index].is_deprecated, old_index, new_index)

    for _score, old_index, new_index in sorted(candidates, key=priority):
        if old_index in pairs or new_index in used_new:
            continue
        pairs[old_index] = (new_index, kind)
        used_new.add(new_index)


def score_or_zero(old_note, new_card):
    score = similarity(old_note.front, old_note.back, *new_card)
    return score if score is not None else 0.0


def pair_by_key(old_notes, new_cards, key, kind, pairs, used_new):
    new_by_key = {}
    for new_index, card in enumerate(new_cards):
        if new_index not in used_new:
            new_by_key.setdefault(key(*card), []).append(new_index)

    candidates = []
    for old_index, note in enumerate(old_notes):
        if old_index in pairs:
            continue
        for new_index in new_by_key.get(key(note.front, note.back), []):
            candidates.append((score_or_zero(note, new_cards[new_index]), old_index, new_index))
    pair_greedily(candidates, old_notes, kind, pairs, used_new)


def pair_fuzzily(old_notes, new_cards, pairs, used_new):
    candidates = []
    remaining_new = [index for index in range(len(new_cards)) if index not in used_new]
    for old_index, note in enumerate(old_notes):
        if old_index in pairs:
            continue
        for new_index in remaining_new:
            score = similarity(note.front, note.back, *new_cards[new_index])
            if score is not None:
                candidates.append((score, old_index, new_index))
    pair_greedily(candidates, old_notes, FUZZY, pairs, used_new)


def match(old_notes, new_cards):
    """Returns a dict from old note index to (new card index, kind of match)."""
    pairs = {}
    used_new = set()
    pair_by_key(old_notes, new_cards, lambda f, b: (f, b), EXACT, pairs, used_new)
    pair_by_key(old_notes, new_cards, lambda f, b: f, SAME_FRONT, pairs, used_new)
    pair_by_key(old_notes, new_cards, lambda f, b: b, SAME_BACK, pairs, used_new)
    pair_fuzzily(old_notes, new_cards, pairs, used_new)
    return pairs


@dataclass
class SyncReport:
    changed: list[tuple[str, Note, Note]] = field(default_factory=list)
    added: list[Note] = field(default_factory=list)
    deprecated: list[Note] = field(default_factory=list)
    revived: list[Note] = field(default_factory=list)

    def is_empty(self):
        return not (self.changed or self.added or self.deprecated or self.revived)


def sync_notes(old_notes, new_cards, guid_seed):
    """Returns the notes for the new export file and a report of what changed.

    Old notes keep their position, so that the file's diff stays small. New notes are appended.
    """
    pairs = match(old_notes, new_cards)
    report = SyncReport()
    notes = []

    for old_index, old in enumerate(old_notes):
        note = Note(old.guid, old.front, old.back, list(old.tags))
        if old_index in pairs:
            new_index, kind = pairs[old_index]
            note.front, note.back = new_cards[new_index]
            note.set_deprecated(False)
            if (note.front, note.back) != (old.front, old.back):
                report.changed.append((kind, old, note))
            if old.is_deprecated:
                report.revived.append(note)
        else:
            if not old.is_deprecated:
                report.deprecated.append(note)
            note.set_deprecated(True)
        notes.append(note)

    taken_guids = {note.guid for note in old_notes}
    used_new = {new_index for new_index, _kind in pairs.values()}
    unpaired = sorted(card for index, card in enumerate(new_cards) if index not in used_new)
    for front, back in unpaired:
        guid = make_guid(f"{guid_seed}|{front}|{back}", taken_guids)
        taken_guids.add(guid)
        note = Note(guid, front, back)
        notes.append(note)
        report.added.append(note)

    return notes, report

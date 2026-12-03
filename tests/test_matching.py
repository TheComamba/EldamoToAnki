from eldamo_to_anki.anki_export import DEPRECATED_TAG, Note
from eldamo_to_anki.matching import (
    EXACT,
    FUZZY,
    SAME_BACK,
    SAME_FRONT,
    match,
    parse_card,
    similarity,
    sync_notes,
)


def note(guid, front, back, tags=None):
    return Note(guid, front, back, list(tags or []))


def test_parse_card_splits_forms_glosses_and_part_of_speech():
    card = parse_card("nandelë [ñ-]; *nó (prep)", "harping; (lit.) long cycle (n)")
    assert card.forms == {"nandele", "no"}
    assert card.glosses == {"harping", "long cycle"}
    assert card.part_of_speech == "n"


def test_parse_card_strips_to_from_verbs():
    assert parse_card("cen-", "to see (vb)").glosses == {"see"}


def test_similar_spelling_with_shared_gloss_is_accepted():
    assert similarity("lillumë", "many times; often (adv)", "rillumë", "many times (adv)")


def test_similar_spelling_without_shared_gloss_is_rejected():
    assert similarity("immanna", "*to anywhere (adv)", "imanna", "to the place (adv)") is None


def test_same_spelling_and_part_of_speech_is_accepted():
    assert similarity("hyarma; hyarmen", "left hand (n)", "hyarma", "left-hand [side] (n)")


def test_same_spelling_with_other_part_of_speech_and_meaning_is_rejected():
    assert similarity("lar", "fat (n)", "lar", "ear (adj)") is None


def test_shared_meaning_without_shared_spelling_is_rejected():
    assert similarity("lelya-", "to go (vb)", "menta-", "to go (vb)") is None


def test_match_passes_in_order():
    old = [
        note("a", "x", "one (n)"),
        note("b", "y", "two (n)"),
        note("c", "z", "three (n)"),
        note("d", "nandelë", "harping; *repetition (n)"),
    ]
    new = [
        ("x", "one (n)"),
        ("y", "zwei (n)"),
        ("w", "three (n)"),
        ("nandelë [ñ-]", "harping (n)"),
    ]
    assert match(old, new) == {
        0: (0, EXACT),
        1: (1, SAME_FRONT),
        2: (2, SAME_BACK),
        3: (3, FUZZY),
    }


def test_match_is_one_to_one():
    old = [note("a", "nó", "before (prep)"), note("b", "nó", "before (prep)")]
    new = [("nó", "before (prep)")]
    assert match(old, new) == {0: (0, EXACT)}


def test_split_card_keeps_note_on_best_half():
    old = [note("a", "nó (prep conj)", "after; behind; yester- (prep conj)")]
    new = [("nó", "after; behind; yester- (prep)"), ("nólöa", "yesteryear (n)")]
    assert match(old, new) == {0: (0, FUZZY)}


def test_live_note_wins_over_deprecated_note():
    old = [note("a", "ná", "yes (interj)", [DEPRECATED_TAG]), note("b", "ná", "yes (interj)")]
    assert match(old, [("ná", "yes (interj)")]) == {1: (0, EXACT)}


def test_sync_updates_deprecates_and_adds():
    old = [
        note("a", "x", "one (n)", ["leech"]),
        note("b", "gone", "away (adv)", ["leech"]),
    ]
    new = [("x", "uno (n)"), ("fresh", "new (adj)")]
    notes, report = sync_notes(old, new, "Test")

    assert [(n.guid, n.front, n.back) for n in notes[:2]] == [
        ("a", "x", "uno (n)"),
        ("b", "gone", "away (adv)"),
    ]
    assert notes[0].tags == ["leech"]
    assert notes[1].tags == ["leech", DEPRECATED_TAG]
    assert (notes[2].front, notes[2].back) == ("fresh", "new (adj)")
    assert notes[2].guid not in {"a", "b"}
    assert len(report.changed) == 1
    assert report.added == [notes[2]]
    assert report.deprecated == [notes[1]]
    assert report.revived == []


def test_sync_revives_deprecated_note():
    old = [note("a", "x", "one (n)", [DEPRECATED_TAG])]
    notes, report = sync_notes(old, [("x", "one (n)")], "Test")
    assert notes[0].tags == []
    assert report.revived == [notes[0]]


def test_sync_does_not_report_note_that_stays_deprecated():
    old = [note("a", "x", "one (n)", [DEPRECATED_TAG])]
    notes, report = sync_notes(old, [], "Test")
    assert notes[0].tags == [DEPRECATED_TAG]
    assert report.is_empty()


def test_sync_is_idempotent():
    old = [note("a", "x", "one (n)"), note("b", "gone", "away (adv)")]
    new = [("x", "one (n)"), ("fresh", "new (adj)"), ("other", "more (adv)")]
    first, _ = sync_notes(old, new, "Test")
    second, report = sync_notes(first, new, "Test")
    assert first == second
    assert report.is_empty()


def test_new_guids_are_deterministic():
    new = [("fresh", "new (adj)")]
    first, _ = sync_notes([], new, "Test")
    second, _ = sync_notes([], new, "Test")
    assert first[0].guid == second[0].guid

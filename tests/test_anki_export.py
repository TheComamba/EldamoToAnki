from eldamo_to_anki.anki_export import (
    DEPRECATED_TAG,
    Note,
    make_guid,
    read_export,
    read_output,
    write_export,
)

EXPORT = (
    "#separator:tab\n"
    "#html:true\n"
    "#guid column:1\n"
    "#tags column:4\n"
    "c+<k:Ye%i%\t-(i)llo; -stë\tyou (dual) (suf)\t\n"
    '"q$XP.h#09p"\t-dur; -nur\t-servant (suf)\t\n'
    f"abc\tná\tyes (interj)\tleech {DEPRECATED_TAG}\n"
)


def test_export_round_trip_keeps_file_unchanged(tmp_path):
    path = tmp_path / "export.txt"
    path.write_text(EXPORT, encoding="utf-8")

    preamble, notes = read_export(path)
    assert len(preamble) == 4
    assert notes[1].guid == '"q$XP.h#09p"'
    assert notes[2].tags == ["leech", DEPRECATED_TAG]
    assert notes[2].is_deprecated

    write_export(path, preamble, notes)
    assert path.read_text(encoding="utf-8") == EXPORT


def test_read_output(tmp_path):
    path = tmp_path / "output.txt"
    path.write_text("corto|circle (n)\ncostaima|debatable (adj)\n", encoding="utf-8")
    assert read_output(path) == [("corto", "circle (n)"), ("costaima", "debatable (adj)")]


def test_set_deprecated_keeps_other_tags():
    note = Note("a", "x", "y", ["leech"])
    note.set_deprecated(True)
    note.set_deprecated(True)
    assert note.tags == ["leech", DEPRECATED_TAG]
    note.set_deprecated(False)
    assert note.tags == ["leech"]


def test_make_guid_needs_no_quoting_and_avoids_taken_guids():
    guid = make_guid("seed", set())
    assert len(guid) == 10
    assert guid.isalnum()
    assert make_guid("seed", {guid}) != guid

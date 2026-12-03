from eldamo_to_anki.readme_counts import count_cards, update_counts

README = (
    "The lists are:\n"
    "- [Quenya](https://example.org/output/Quenya.txt) (ca. 2200 cards)\n"
    "- [Telerin](https://example.org/output/Telerin.txt) (ca. 200 words)\n"
    "- [Sindarin](https://example.org/output/Sindarin.txt) (1186 cards)\n"
    "Some other text (ca. 5 cards)\n"
)


def test_update_counts_replaces_every_listed_count():
    counts = {"Quenya.txt": 2212, "Telerin.txt": 208, "Sindarin.txt": 1190}
    assert update_counts(README, counts) == (
        "The lists are:\n"
        "- [Quenya](https://example.org/output/Quenya.txt) (2212 cards)\n"
        "- [Telerin](https://example.org/output/Telerin.txt) (208 cards)\n"
        "- [Sindarin](https://example.org/output/Sindarin.txt) (1190 cards)\n"
        "Some other text (ca. 5 cards)\n"
    )


def test_count_cards_ignores_blank_lines(tmp_path):
    path = tmp_path / "list.txt"
    path.write_text("corto|circle (n)\n\ncostaima|debatable (adj)\n", encoding="utf-8")
    assert count_cards(path) == 2

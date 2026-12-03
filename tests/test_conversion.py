import unittest
from types import SimpleNamespace

from eldamo_to_anki.conversion import split_word_map, words_to_maps


class TestConversion(unittest.TestCase):
    def test_words_with_several_translations_are_split_at_comma_or_semicolon(self):
        words = {"tolkienian_word": "sívë", "english_word": "knowing, peace; as", "test": "test"}
        maps = split_word_map(words)
        self.assertEqual(len(maps), 3)
        self.assertEqual(maps[0]["english_word"], "knowing")
        self.assertEqual(maps[0]["test"], "test")
        self.assertEqual(maps[1]["english_word"], "peace")
        self.assertEqual(maps[1]["test"], "test")
        self.assertEqual(maps[2]["english_word"], "as")
        self.assertEqual(maps[2]["test"], "test")

    def test_verbs_with_several_translations_get_to_prepended(self):
        words = {
            "tolkienian_word": "gwathra",
            "english_word": "to dim, obscure",
            "part_of_speech": "vb",
        }
        maps = split_word_map(words)
        self.assertEqual(len(maps), 2)
        self.assertEqual(maps[0]["english_word"], "to dim")
        self.assertEqual(maps[1]["english_word"], "to obscure")

    def test_to_prepending_respects_markers(self):
        words = {
            "tolkienian_word": "bla",
            "english_word": "to be, *to not be, €to something, (lit.) to verily exist",
            "part_of_speech": "vb",
        }
        maps = split_word_map(words)
        self.assertEqual(len(maps), 4)
        self.assertEqual(maps[0]["english_word"], "to be")
        self.assertEqual(maps[1]["english_word"], "*to not be")
        self.assertEqual(maps[2]["english_word"], "€to something")
        self.assertEqual(maps[3]["english_word"], "(lit.) to verily exist")

    def test_to_is_not_prepended_for_defective_verbs(self):
        words = {
            "tolkienian_word": "bla",
            "english_word": (
                "can, could, may, might, must, ought, quoth, said, says, shall, should, would"
            ),
            "part_of_speech": "vb",
        }
        maps = split_word_map(words)
        self.assertEqual(maps[0]["english_word"], "can")
        self.assertEqual(maps[1]["english_word"], "could")
        self.assertEqual(maps[2]["english_word"], "may")
        self.assertEqual(maps[3]["english_word"], "might")
        self.assertEqual(maps[4]["english_word"], "must")
        self.assertEqual(maps[5]["english_word"], "ought")
        self.assertEqual(maps[6]["english_word"], "quoth")
        self.assertEqual(maps[7]["english_word"], "said")
        self.assertEqual(maps[8]["english_word"], "says")
        self.assertEqual(maps[9]["english_word"], "shall")
        self.assertEqual(maps[10]["english_word"], "should")
        self.assertEqual(maps[11]["english_word"], "would")

    def test_to_prepending_preserves_lit_at_front(self):
        words = {"tolkienian_word": "bla", "english_word": "(lit.) bla", "part_of_speech": "vb"}
        maps = split_word_map(words)
        self.assertEqual(len(maps), 1)
        self.assertEqual(maps[0]["english_word"], "(lit.) to bla")

    def test_to_prepending_preserves_orig_at_front(self):
        words = {"tolkienian_word": "bla", "english_word": "(orig.) bla", "part_of_speech": "vb"}
        maps = split_word_map(words)
        self.assertEqual(len(maps), 1)
        self.assertEqual(maps[0]["english_word"], "(orig.) to bla")

    def test_words_are_only_split_outside_parenthesis(self):
        words = {
            "tolkienian_word": "cólima",
            "english_word": (
                "bearable, light (of burdens and things comparable, troubles, labors, afflications)"
            ),
        }
        maps = split_word_map(words)
        self.assertEqual(len(maps), 2)
        self.assertEqual(maps[0]["english_word"], "bearable")
        self.assertEqual(
            maps[1]["english_word"],
            "light (of burdens and things comparable, troubles, labors, afflications)",
        )

        words = {"tolkienian_word": "test", "english_word": "test1, test2 [test3, test4]"}
        maps = split_word_map(words)
        self.assertEqual(len(maps), 2)
        self.assertEqual(maps[0]["english_word"], "test1")
        self.assertEqual(maps[1]["english_word"], "test2 [test3, test4]")

    def test_words_to_maps_splits_translations_at_comma_or_semicolon(self):
        words = [
            {"v": "sívë", "gloss": "knowing, peace; as"},
        ]
        categories = []
        args = SimpleNamespace(verbose=False, neo=False, include_archaic=False)
        maps = words_to_maps(words, categories, args)
        self.assertEqual(len(maps), 3)
        self.assertEqual(maps[0]["english_word"], "knowing")
        self.assertEqual(maps[1]["english_word"], "peace")
        self.assertEqual(maps[2]["english_word"], "as")

    def test_stem_is_added(self):
        words = [
            {"v": "Narquelion", "gloss": "Autumn", "stem": "Narqeliond-"},
        ]
        categories = []
        args = SimpleNamespace(verbose=False, neo=False, include_archaic=False)
        maps = words_to_maps(words, categories, args)
        self.assertEqual(len(maps), 1)
        self.assertEqual(maps[0]["tolkienian_word"], "Narquelion (Narqeliond-)")

    def test_spelling_is_normalised_also_for_stem(self):
        words = [
            {"v": "serke", "gloss": "blood", "stem": "serki-", "l": "q"},
        ]
        categories = []
        args = SimpleNamespace(verbose=False, neo=False, include_archaic=False)
        maps = words_to_maps(words, categories, args)
        self.assertEqual(len(maps), 1)
        self.assertEqual(maps[0]["tolkienian_word"], "sercë (serci-)")


if __name__ == "__main__":
    unittest.main()

import unittest

from eldamo_to_anki.deduplication import (
    add_uniqueness_via_field,
    are_english_duplicates,
    are_tolkienian_duplicates,
    make_tolkienian_duplicates_unique,
    merge_duplicates,
)


class TestDeduplication(unittest.TestCase):
    def test_words_are_tolkienian_duplicates(self):
        word = {
            "tolkienian_word": "tolkienian",
            "english_word": "english",
            "extra_info": "extra",
            "part_of_speech": "n",
        }

        no_tolkienian = word.copy()
        no_tolkienian["tolkienian_word"] = None
        self.assertFalse(are_tolkienian_duplicates(word, no_tolkienian))

        other_tolkienian = word.copy()
        other_tolkienian["tolkienian_word"] = "other"
        self.assertFalse(are_tolkienian_duplicates(word, other_tolkienian))

        other_english = word.copy()
        other_english["english_word"] = "other"
        self.assertTrue(are_tolkienian_duplicates(word, other_english))

        other_extra = word.copy()
        other_extra["extra_info"] = "other"
        self.assertFalse(are_tolkienian_duplicates(word, other_extra))

        other_pos = word.copy()
        other_pos["part_of_speech"] = "other"
        self.assertTrue(are_tolkienian_duplicates(word, other_pos))

    def test_words_are_english_duplicates(self):
        word = {
            "tolkienian_word": "tolkienian",
            "english_word": "english",
            "extra_info": "extra",
            "part_of_speech": "n",
        }

        no_english = word.copy()
        no_english["english_word"] = None
        self.assertFalse(are_english_duplicates(word, no_english))

        other_tolkienian = word.copy()
        other_tolkienian["tolkienian_word"] = "other"
        self.assertTrue(are_english_duplicates(word, other_tolkienian))

        other_english = word.copy()
        other_english["english_word"] = "other"
        self.assertFalse(are_english_duplicates(word, other_english))

        other_extra = word.copy()
        other_extra["extra_info"] = "other"
        self.assertTrue(are_english_duplicates(word, other_extra))

        other_pos = word.copy()
        other_pos["part_of_speech"] = "other"
        self.assertFalse(are_english_duplicates(word, other_pos))

        english_variant = word.copy()
        english_variant["tolkienian_word"] = "other"
        english_variant["english_word"] = "*" + word["english_word"]
        self.assertTrue(are_english_duplicates(word, english_variant))

    def test_invalid_words_are_not_duplicates(self):
        word = {
            "tolkienian_word": None,
            "english_word": None,
            "stem": "stem",
            "extra_info": "extra",
            "part_of_speech": "n",
        }

        self.assertFalse(are_tolkienian_duplicates(word, word))
        self.assertFalse(are_english_duplicates(word, word))

    def test_adding_uniqueness_via_field_with_all_the_same_adds_nothing(self):
        words = [
            {"tolkienian_word": "sívë", "english_word": "knowing", "test": "test"},
            {"tolkienian_word": "sívë", "english_word": "peace", "test": "test"},
            {"tolkienian_word": "sívë", "english_word": "as", "test": "test"},
        ]
        add_uniqueness_via_field(words, "test")
        for word in words:
            self.assertNotIn("extra_info", word)

    def test_adding_uniqueness_via_field_with_one_deviant_adds_to_all(self):
        words = [
            {"tolkienian_word": "sívë", "english_word": "knowing", "test": "test"},
            {"tolkienian_word": "sívë", "english_word": "peace", "test": "test"},
            {"tolkienian_word": "sívë", "english_word": "as", "test": "noodle"},
        ]
        add_uniqueness_via_field(words, "test")
        self.assertEqual(words[0]["extra_info"], "test")
        self.assertEqual(words[1]["extra_info"], "test")
        self.assertEqual(words[2]["extra_info"], "noodle")

    def test_merging_tolkienian_duplicates(self):
        words = [
            {"tolkienian_word": "sívë", "english_word": "knowing"},
            {"tolkienian_word": "sívë", "english_word": "peace"},
            {"tolkienian_word": "sívë", "english_word": "as"},
        ]
        merge_duplicates(words, "english_word")
        self.assertEqual(words[0]["english_word"], "as; knowing; peace")
        self.assertIsNone(words[1]["english_word"])
        self.assertIsNone(words[2]["english_word"])

    def test_lit_is_at_the_end_when_merging_duplicates(self):
        words = [
            {"tolkienian_word": "Anarya", "english_word": "Sunday"},
            {"tolkienian_word": "Anarya", "english_word": "(lit.) Sun-day"},
        ]
        merge_duplicates(words, "english_word")
        self.assertEqual(words[0]["english_word"], "Sunday; (lit.) Sun-day")

    def test_orig_is_at_the_end_when_merging_duplicates(self):
        words = [
            {"tolkienian_word": "Anarya", "english_word": "Sunday"},
            {"tolkienian_word": "Anarya", "english_word": "(orig.) Sun-day"},
        ]
        merge_duplicates(words, "english_word")
        self.assertEqual(words[0]["english_word"], "Sunday; (orig.) Sun-day")

    def test_non_alphabeticals_are_at_the_end_when_merging_duplicates(self):
        words = [
            {"tolkienian_word": "Anarya", "english_word": "(lit.) ice-drop"},
            {"tolkienian_word": "Anarya", "english_word": "*icicle"},
            {"tolkienian_word": "Anarya", "english_word": "icy-ice-ice"},
        ]
        merge_duplicates(words, "english_word")
        self.assertEqual(words[0]["english_word"], "icy-ice-ice; *icicle; (lit.) ice-drop")

    def test_merging_tolkienian_true_duplicates(self):
        words = [
            {"tolkienian_word": "cenya", "english_word": "*seeing"},
            {"tolkienian_word": "cenya", "english_word": "*seeing"},
        ]
        merge_duplicates(words, "english_word")
        self.assertEqual(words[0]["english_word"], "*seeing")
        self.assertIsNone(words[1]["english_word"])

    def test_merging_duplicates_with_provided_alternatives(self):
        words = [
            {"tolkienian_word": "(a)lá", "english_word": "yes"},
            {"tolkienian_word": "lá", "english_word": "yes"},
            {"tolkienian_word": "alá", "english_word": "yes"},
        ]
        merge_duplicates(words, "tolkienian_word")
        self.assertEqual(words[0]["tolkienian_word"], "(a)lá")
        self.assertIsNone(words[1]["tolkienian_word"])

    def test_merging_duplicates_with_some_provided_alternatives(self):
        words = [
            {"tolkienian_word": "(a)lá", "english_word": "yes"},
            {"tolkienian_word": "lá", "english_word": "yes"},
            {"tolkienian_word": "alá", "english_word": "yes"},
            {"tolkienian_word": "test", "english_word": "yes"},
        ]
        merge_duplicates(words, "tolkienian_word")
        self.assertEqual(words[0]["tolkienian_word"], "(a)lá; test")
        self.assertIsNone(words[1]["tolkienian_word"])
        self.assertIsNone(words[2]["tolkienian_word"])

    def test_make_tolkienian_duplicates_unique_does_add_extra_info_for_duplicates(self):
        words = [
            {"tolkienian_word": "gaer", "english_word": "awful", "category": "Emotion"},
            {"tolkienian_word": "gaer", "english_word": "red"},
        ]
        make_tolkienian_duplicates_unique(words)
        self.assertEqual(words[0]["extra_info"], "Emotion")
        self.assertNotIn("extra_info", words[1])

    def test_make_tolkienian_duplicates_unique_does_not_add_extra_info_for_true_duplicates(self):
        words = [
            {"tolkienian_word": "cenya", "english_word": "*seeing", "category": "Sense Perception"},
            {"tolkienian_word": "cenya", "english_word": "*seeing"},
        ]
        make_tolkienian_duplicates_unique(words)
        self.assertNotIn("extra_info", words[0])
        self.assertNotIn("extra_info", words[1])


if __name__ == "__main__":
    unittest.main()

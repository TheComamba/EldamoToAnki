import unittest

from eldamo_to_anki.variants import remove_duplicate_translations


class TestVariants(unittest.TestCase):
    def test_remove_duplicate_translations_with_asterisk(self):
        words = ["bla", "*bla"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["bla"])

    def test_remove_duplicate_translations_with_question_mark(self):
        words = ["bla", "?bla"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["bla"])

    def test_remove_duplicate_translations_with_accent(self):
        words = ["â", "á", "a"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["a", "â"])

        words = ["Â", "Á", "A"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["A", "Â"])

        words = ["ê", "é", "e"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["e", "ê"])

        words = ["Ê", "É", "E"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["E", "Ê"])

        words = ["î", "í", "i"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["i", "î"])

        words = ["Î", "Í", "I"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["I", "Î"])

        words = ["ô", "ó", "o"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["o", "ô"])

        words = ["Ô", "Ó", "O"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["O", "Ô"])

        words = ["û", "ú", "u"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["u", "û"])

        words = ["Û", "Ú", "U"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["U", "Û"])

        words = ["ŷ", "ý", "y"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["y", "ŷ"])

        words = ["Ŷ", "Ý", "Y"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["Y", "Ŷ"])

    def test_remove_duplicate_translations_with_trema(self):
        words = ["ä", "a"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["ä"])

        words = ["Ä", "A"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["Ä"])

        words = ["ë", "e"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["ë"])

        words = ["Ë", "E"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["Ë"])

        words = ["ï", "i"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["ï"])

        words = ["Ï", "I"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["Ï"])

        words = ["ö", "o"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["ö"])

        words = ["Ö", "O"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["Ö"])

        words = ["ü", "u"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["ü"])

        words = ["Ü", "U"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["Ü"])

        words = ["ÿ", "y"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["ÿ"])

        words = ["Ÿ", "Y"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["Ÿ"])

    def test_remove_case_insensitive_duplicate_translations(self):
        words = ["autumn", "Autumn"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["Autumn"])

    def test_remove_parenthesis_duplicate_translations(self):
        words = ["l(h)ô", "lô"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["l(h)ô"])

    def test_remove_parenthesis_and_space_duplicate_translations(self):
        words = ["end", "(the) end"]
        deduped = remove_duplicate_translations(words)
        self.assertEqual(deduped, ["(the) end"])


if __name__ == "__main__":
    unittest.main()

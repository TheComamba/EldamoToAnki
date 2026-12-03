import unittest

from eldamo_to_anki.output import format_word


class TestOutput(unittest.TestCase):
    def test_formatting_simple_word(self):
        word = {"tolkienian_word": "hîr", "english_word": "lord"}
        formatted = format_word(word)
        self.assertEqual(formatted, "hîr|lord\n")

    def test_formatting_word_with_extra_info(self):
        word = {"tolkienian_word": "hîr", "english_word": "lord", "extra_info": "extra"}
        formatted = format_word(word)
        self.assertEqual(formatted, "hîr (extra)|lord\n")

    def test_formatting_word_with_part_of_speech(self):
        word = {"tolkienian_word": "hîr", "english_word": "lord", "part_of_speech": "n"}
        formatted = format_word(word)
        self.assertEqual(formatted, "hîr|lord (n)\n")

    def test_formatting_word_with_all(self):
        word = {
            "tolkienian_word": "mísë",
            "english_word": "grey",
            "extra_info": "extra",
            "part_of_speech": "adj",
        }
        formatted = format_word(word)
        self.assertEqual(formatted, "mísë (extra)|grey (adj)\n")


if __name__ == "__main__":
    unittest.main()

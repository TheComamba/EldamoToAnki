import unittest

from eldamo_to_anki.transformations import (
    include_tengwar_info,
    normalise_quenya_spelling,
    remove_deprecated_translations,
    remove_origin_marker,
)


class TestTransformations(unittest.TestCase):
    def test_include_tengwar_info(self):
        word = {"tolkienian_word": "mísë", "tengwar": "þ"}
        include_tengwar_info(word)
        self.assertEqual(word["tolkienian_word"], "mísë [þ]")

    def test_include_tengwar_info_for_any_language(self):
        word = {"language": "s", "tolkienian_word": "gaur", "tengwar": "ng-"}
        include_tengwar_info(word)
        self.assertEqual(word["tolkienian_word"], "gaur [ng-]")

    def test_do_not_include_tengwar_info_for_quenya_w(self):
        word = {"language": "q", "tolkienian_word": "vingë", "tengwar": "w"}
        include_tengwar_info(word)
        self.assertEqual(word["tolkienian_word"], "vingë")

    def test_include_implicit_tengwar_info_for_thule(self):
        word = {"language": "q", "tolkienian_word": "míþë"}
        include_tengwar_info(word)
        self.assertEqual(word["tolkienian_word"], "mísë [þ]")

    def test_include_implicit_tengwar_info_for_w(self):
        word = {"language": "q", "tolkienian_word": "wilya"}  # Replaced at beginning of word
        include_tengwar_info(word)
        self.assertEqual(word["tolkienian_word"], "vilya")  # No mention of the original spelling

        word = {"language": "q", "tolkienian_word": "Wilya"}  # Also works for capital letter
        include_tengwar_info(word)
        self.assertEqual(word["tolkienian_word"], "Vilya")

        word = {"language": "q", "tolkienian_word": "awalda"}  # Replaced after vowel
        include_tengwar_info(word)
        self.assertEqual(word["tolkienian_word"], "avalda")

        word = {"language": "q", "tolkienian_word": "aiwendil"}  # Not replaced after ai
        include_tengwar_info(word)
        self.assertEqual(word["tolkienian_word"], "aiwendil")

        word = {"language": "q", "tolkienian_word": "oiwa"}  # Not replaced after oi
        include_tengwar_info(word)
        self.assertEqual(word["tolkienian_word"], "oiwa")

        word = {"language": "q", "tolkienian_word": "inwe"}  # Not replaced after consonant
        include_tengwar_info(word)
        self.assertEqual(word["tolkienian_word"], "inwe")

    def test_include_implicit_tengwar_info_for_initial_ng(self):
        word = {"language": "q", "tolkienian_word": "ñauna-"}
        include_tengwar_info(word)
        self.assertEqual(word["tolkienian_word"], "nauna- [ñ-]")

        word = {"language": "q", "tolkienian_word": "Ñoldo"}
        include_tengwar_info(word)
        self.assertEqual(word["tolkienian_word"], "Noldo [ñ-]")

    def test_include_implicit_tengwar_info_operates_on_neo_quenya(self):
        word = {"language": "nq", "tolkienian_word": "míþë"}
        include_tengwar_info(word)
        self.assertEqual(word["tolkienian_word"], "mísë [þ]")

    def test_include_implicit_tengwar_info_only_operates_on_quenya(self):
        word = {"language": "t", "tolkienian_word": "þarma"}
        include_tengwar_info(word)
        self.assertEqual(word["tolkienian_word"], "þarma")

    def test_removing_deprecated_translation(self):
        word = {"tolkienian_word": "céva", "english_word": "fresh, new, ⚠️renewed"}
        remove_deprecated_translations(word)
        self.assertEqual(word["english_word"], "fresh, new")

        word = {"tolkienian_word": "curu", "english_word": "skill; ⚠️[ᴱQ.] magic, wizardry"}
        remove_deprecated_translations(word)
        self.assertEqual(word["english_word"], "skill")

    def test_removing_origin_marker(self):
        word = {"tolkienian_word": "curu", "english_word": "skill; [ᴱQ.] magic, wizardry"}
        remove_origin_marker(word)
        self.assertEqual(word["english_word"], "skill; magic, wizardry")

    def test_normalise_quenya_spelling(self):
        word = {"language": "q", "tolkienian_word": "aksa akwa aka aqa aqua"}
        normalise_quenya_spelling(word)
        self.assertEqual(word["tolkienian_word"], "axa aqua aca aqua aqua")

        word = {"language": "q", "tolkienian_word": "Ksa Kwa Ka Qa Qua"}
        normalise_quenya_spelling(word)
        self.assertEqual(word["tolkienian_word"], "Xa Qua Ca Qua Qua")

        word = {"language": "q", "tolkienian_word": "(e)vilye"}
        normalise_quenya_spelling(word)
        self.assertEqual(word["tolkienian_word"], "(e)vilyë")

        word = {"language": "q", "tolkienian_word": "ea eo ie oa Ea Eo Ie Oa"}
        normalise_quenya_spelling(word)
        self.assertEqual(word["tolkienian_word"], "ëa ëo ië öa Ëa Ëo Ië Öa")

        word = {"language": "q", "tolkienian_word": "eä eö ïe oä Eä Eö Ïe Oä"}
        normalise_quenya_spelling(word)
        self.assertEqual(word["tolkienian_word"], "ëa ëo ië öa Ëa Ëo Ië Öa")


if __name__ == "__main__":
    unittest.main()

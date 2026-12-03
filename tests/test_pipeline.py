import unittest
import xml.etree.ElementTree as ET
from types import SimpleNamespace

from eldamo_to_anki.conversion import words_to_maps
from eldamo_to_anki.deduplication import remove_duplications
from eldamo_to_anki.filtering import filtered_words
from eldamo_to_anki.output import format_words
from generate import main, parse_args
from tests.helpers import dict_to_xml, list_to_xml


class TestPipeline(unittest.TestCase):
    def test_generating_sindarin_does_not_throw(self):
        args = parse_args(["sindarin"])
        main(args)

    def test_imbe(self):
        words = [
            {"l": "eq", "v": "imbe", "speech": "n", "gloss": "hive", "cat": "AN_BE"},
            {"l": "q", "v": "imbë¹", "speech": "prep adv", "gloss": "between, among"},
            {"l": "mq", "v": "imbe¹", "speech": "adv", "gloss": "in(wards)"},
            {
                "l": "q",
                "v": "imbë²",
                "speech": "n",
                "ngloss": "deep valley, (wide) ravine, [ᴹQ.] glen, dell, (lit.) tween-land",
                "cat": "PW_VA",
            },
            {
                "l": "mq",
                "v": "imbe²",
                "speech": "n",
                "gloss": "dell, deep vale, ravine, glen",
                "cat": "PW_VA",
            },
            {"l": "nq", "v": "nieres", "speech": "n", "gloss": "hive"},
        ]
        categories = [{"id": "AN", "label": "Animals"}, {"id": "PW", "label": "Physical World"}]
        args = SimpleNamespace(
            verbose=False,
            neo=True,
            language="quenya",
            include_archaic=False,
            include_deprecated=False,
            include_origin=False,
        )
        root = list_to_xml(words)
        words = root.findall(".//word")
        maps = words_to_maps(words, categories, args)
        maps = remove_duplications(maps)
        formatted = format_words(maps)

        expected = [
            "imbë (adv)|in(wards) (adv)\n",
            "imbë (n, Physical World)|"
            "(wide) ravine; deep vale; deep valley; dell; glen; (lit.) tween-land (n)\n",
            "imbë (prep adv)|among; between (prep adv)\n",
            "imbë; niëres|hive (n)\n",
        ]

        self.assertEqual(formatted, expected)

    def test_one_ninth(self):
        root = ET.Element("words")
        huestya = dict_to_xml(
            "word",
            {
                "l": "eq",
                "v": "huest(y)a",
                "speech": "adj",
                "gloss": "one ninth",
                "deprecated": {"l": "q", "v": "ne(re)sta"},
            },
        )
        huetya = dict_to_xml(
            "word",
            {
                "l": "eq",
                "v": "huetya",
                "speech": "adj",
                "gloss": "one ninth",
                "see": {"l": "eq", "v": "huest(y)a"},
            },
        )
        huestya.append(huetya)
        neresta = dict_to_xml(
            "word", {"l": "q", "v": "ne(re)sta", "speech": "fraction", "gloss": "one ninth"}
        )
        huesto = dict_to_xml(
            "word",
            {
                "l": "eq",
                "v": "huesto",
                "speech": "fraction",
                "gloss": "one ninth",
                "deprecated": {"l": "q", "v": "ne(re)sta"},
            },
        )
        huetto = dict_to_xml(
            "word",
            {
                "l": "eq",
                "v": "huetto",
                "speech": "fraction",
                "gloss": "one ninth",
                "see": {"l": "eq", "v": "huesto"},
            },
        )
        huesto.append(huetto)
        neresta.append(huesto)
        nersat = dict_to_xml(
            "word",
            {
                "l": "q",
                "v": "nersat",
                "speech": "fraction",
                "gloss": "one ninth",
                "deprecated": {"l": "q", "v": "ne(re)sta"},
            },
        )
        neresta.append(nersat)
        root.append(huestya)
        root.append(neresta)

        words = root.findall(".//word")
        self.assertEqual(len(words), 6)

        args = SimpleNamespace(
            verbose=False,
            neo=True,
            language="quenya",
            include_archaic=False,
            include_deprecated=False,
            include_origin=False,
        )
        language_ids = ["eq", "mq", "q", "nq"]
        speech_types_to_exclude = []
        categories = []
        filtered = filtered_words(args, language_ids, speech_types_to_exclude, words)
        maps = words_to_maps(filtered, categories, args)
        formatted = format_words(maps)

        expected = ["ne(re)sta|one ninth (fraction)\n"]

        self.assertEqual(formatted, expected)


if __name__ == "__main__":
    unittest.main()

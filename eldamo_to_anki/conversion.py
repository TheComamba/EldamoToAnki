import copy
import re

from eldamo_to_anki.data import debug_print_word
from eldamo_to_anki.languages import is_quenya
from eldamo_to_anki.output import DELIMITER
from eldamo_to_anki.transformations import (
    include_stem_info,
    include_tengwar_info,
    normalise_quenya_spelling,
    remove_archaic_translations,
    remove_deprecated_translations,
    remove_duplication_marker,
    remove_origin_marker,
)

UNGLOSSED = "[unglossed]"

DEFUNCT_VERBS = [
    "can",
    "could",
    "may",
    "might",
    "must",
    "ought",
    "quoth",
    "said",
    "says",
    "shall",
    "should",
    "would",
]


def find_referenced_word(referencer, all_words):
    see_element = referencer.find("see")
    if see_element is None:
        return None
    reference = see_element.get("v")
    if reference is None:
        return None
    for word in all_words:
        if word.get("v") == reference:
            return word
    return None


def find_translation(all_words, word, args):
    english_word = None
    if args.neo:
        english_word = word.get("ngloss")
    if english_word == UNGLOSSED:
        english_word = None
    if english_word is None:
        english_word = word.get("gloss")
    if english_word == UNGLOSSED:
        english_word = None
    if english_word is None:
        referenced_word = find_referenced_word(word, all_words)
        if referenced_word is not None:
            english_word = find_translation(all_words, referenced_word, args)
    return english_word


def get_category(word, categories):
    category_id = word.get("cat")
    if category_id is not None:
        for cat in categories:
            if category_id.startswith(cat.get("id")):
                return cat.get("label")
    return None


def word_to_map(all_words, word, categories, args):
    word_map = {}
    word_map["tolkienian_word"] = word.get("v")
    if word_map.get("tolkienian_word") is None:
        if args.verbose:
            print("Skipping word without value: ")
            debug_print_word(word)
        return None
    word_map["english_word"] = find_translation(all_words, word, args)
    if word_map.get("english_word") is None:
        if args.verbose:
            print("Skipping word without translation: ", word_map.get("tolkienian_word"))
        return None
    word_map["english_word"] = word_map["english_word"].replace("&", "and")
    word_map["part_of_speech"] = word.get("speech")
    word_map["stem"] = word.get("stem")
    word_map["category"] = get_category(word, categories)
    word_map["tengwar"] = word.get("tengwar")
    word_map["language"] = word.get("l")

    for key in word_map:
        if word_map.get(key) is not None:
            word_map[key] = word_map[key].replace(DELIMITER, "")

    if args.neo:
        if not args.include_deprecated:
            remove_deprecated_translations(word_map)
        if not args.include_origin:
            remove_origin_marker(word_map)
    if not args.include_archaic:
        remove_archaic_translations(word_map)

    remove_duplication_marker(word_map)

    include_stem_info(word_map)

    include_tengwar_info(word_map)

    if is_quenya(word_map):
        normalise_quenya_spelling(word_map)

    return word_map


def split_string_outside_parenthesis(string):
    parts = []
    temp = ""
    depth = 0

    for char in string:
        if char in "([{":
            depth += 1
        elif char in ")]}":
            depth -= 1
        elif char in ",;" and depth == 0:
            if temp:
                parts.append(temp)
                temp = ""
            continue
        temp += char

    if temp:
        parts.append(temp)

    return parts


def split_word_map(word_map):
    maps = []
    english_words = split_string_outside_parenthesis(word_map["english_word"])
    for english_word in english_words:
        new_map = copy.deepcopy(word_map)
        english_word = english_word.strip()
        if needs_added_to(word_map, english_word):
            english_word = "to " + english_word
            english_word = english_word.replace("to (lit.)", "(lit.) to")
            english_word = english_word.replace("to (orig.)", "(orig.) to")
        new_map["english_word"] = english_word
        maps.append(new_map)
    return maps


def needs_added_to(word_map, english_word):
    if word_map.get("part_of_speech") != "vb":
        return False
    if english_word.startswith("to "):
        return False
    starts_with_non_alphanumeric_and_then_to = bool(re.match(r"^(?:[^a-zA-Z]?to )", english_word))
    if starts_with_non_alphanumeric_and_then_to:
        return False
    if english_word.startswith("(lit.) to"):
        return False
    if english_word.startswith("(orig.) to"):
        return False
    return english_word not in DEFUNCT_VERBS


def words_to_maps(words, categories, args):
    word_maps = []
    for word in words:
        word_map = word_to_map(words, word, categories, args)
        if word_map is not None:
            split_maps = split_word_map(word_map)
            word_maps.extend(split_maps)
    return word_maps

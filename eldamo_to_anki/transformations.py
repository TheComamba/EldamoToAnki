import re

from eldamo_to_anki.languages import SUPPORTED_LANGUAGES, is_quenya


def include_tengwar_info_for_quenya(word):
    if "þ" in word["tolkienian_word"]:
        word["tolkienian_word"] = word["tolkienian_word"].replace("þ", "s")
        word["tengwar"] = "þ"
    if word["tolkienian_word"].startswith("ñ"):
        word["tolkienian_word"] = "n" + word["tolkienian_word"][1:]
        word["tengwar"] = "ñ-"
    if word["tolkienian_word"].startswith("Ñ"):
        word["tolkienian_word"] = "N" + word["tolkienian_word"][1:]
        word["tengwar"] = "ñ-"
    if word["tolkienian_word"].startswith("w"):
        word["tolkienian_word"] = "v" + word["tolkienian_word"][1:]
    if word["tolkienian_word"].startswith("W"):
        word["tolkienian_word"] = "V" + word["tolkienian_word"][1:]
    w_pattern = r"(?<=[aeiou])(?<!ai)(?<!oi)w"
    if re.search(w_pattern, word["tolkienian_word"]):
        word["tolkienian_word"] = re.sub(w_pattern, "v", word["tolkienian_word"])

    tengwar_info = word.get("tengwar")
    if tengwar_info is not None and tengwar_info != "w":
        word["tolkienian_word"] += f" [{tengwar_info}]"
        del word["tengwar"]
        return


def include_tengwar_info(word):
    if is_quenya(word):
        include_tengwar_info_for_quenya(word)
    else:
        tengwar_info = word.get("tengwar")
        if tengwar_info is not None:
            word["tolkienian_word"] += f" [{tengwar_info}]"
            del word["tengwar"]


def include_stem_info(word):
    tengwar_info = word.get("stem")
    if tengwar_info is not None:
        word["tolkienian_word"] += f" ({tengwar_info})"
        del word["stem"]


def normalise_quenya_spelling(word):
    patterns = [
        (r"kw", "qu"),
        (r"Kw", "Qu"),
        (r"ks", "x"),
        (r"Ks", "X"),
        (r"ea", "ëa"),
        (r"eo", "ëo"),
        (r"ie", "ië"),
        (r"oa", "öa"),
        (r"Ea", "Ëa"),
        (r"Eo", "Ëo"),
        (r"Ie", "Ië"),
        (r"Oa", "Öa"),
        (r"eä", "ëa"),
        (r"eö", "ëo"),
        (r"ïe", "ië"),
        (r"oä", "öa"),
        (r"Eä", "Ëa"),
        (r"Eö", "Ëo"),
        (r"Ïe", "Ië"),
        (r"Oä", "Öa"),
        (r"k(?![ws])", "c"),
        (r"K(?![ws])", "C"),
        (r"q(?![u])", "qu"),
        (r"Q(?![u])", "Qu"),
        (r"e(?=\s|$)", "ë"),
    ]
    for pattern in patterns:
        if re.search(pattern[0], word["tolkienian_word"]):
            word["tolkienian_word"] = re.sub(pattern[0], pattern[1], word["tolkienian_word"])


def remove_origin_marker(word):
    for language in SUPPORTED_LANGUAGES:
        marker = language.get("marker")
        if marker is not None:
            full_marker = f"[{marker}.] "
            word["english_word"] = word["english_word"].replace(full_marker, "")
            full_marker = f"[{marker}.]"
            word["english_word"] = word["english_word"].replace(full_marker, "")


def remove_translations_after_marker(word, marker):
    if marker in word["english_word"]:
        index = word["english_word"].find(marker)
        word["english_word"] = word["english_word"][:index]

    word["english_word"] = word["english_word"].strip()

    if word["english_word"].endswith(",") or word["english_word"].endswith(";"):
        word["english_word"] = word["english_word"][:-1].strip()


def remove_deprecated_translations(word):
    remove_translations_after_marker(word, "⚠️")


def remove_archaic_translations(word):
    remove_translations_after_marker(word, "†")


def remove_duplication_marker(word):
    word["tolkienian_word"] = word["tolkienian_word"].replace("¹", "")
    word["tolkienian_word"] = word["tolkienian_word"].replace("²", "")
    word["tolkienian_word"] = word["tolkienian_word"].replace("³", "")
    word["tolkienian_word"] = word["tolkienian_word"].replace("⁴", "")
    word["tolkienian_word"] = word["tolkienian_word"].replace("⁵", "")
    word["tolkienian_word"] = word["tolkienian_word"].replace("⁶", "")
    word["tolkienian_word"] = word["tolkienian_word"].replace("⁷", "")
    word["tolkienian_word"] = word["tolkienian_word"].replace("⁸", "")
    word["tolkienian_word"] = word["tolkienian_word"].replace("⁹", "")
    word["tolkienian_word"] = word["tolkienian_word"].replace("⁰", "")

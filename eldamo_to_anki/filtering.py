import copy

SPEECH_INDIVIDUAL_NAMES = ["fem-name", "masc-name", "place-name"]
SPEECH_COLLECTIVE_NAMES = "collective-name"
SPEECH_PROPER_NAMES = "proper-name"
SPEECH_PHRASES = "phrase"
SPEECH_EXCLUDES = [
    "grammar",
    "phoneme",
    "phonetic-rule",
    "phonetic-group",
    "phonetics",
    "root",
    "text",
    "?",
]


def get_speech_types_to_exclude(args):
    speech_types = copy.deepcopy(SPEECH_EXCLUDES)
    if not args.individual_names:
        speech_types.extend(SPEECH_INDIVIDUAL_NAMES)
    if not args.collective_names:
        speech_types.append(SPEECH_COLLECTIVE_NAMES)
    if not args.proper_names:
        speech_types.append(SPEECH_PROPER_NAMES)
    if not args.phrases:
        speech_types.append(SPEECH_PHRASES)
    return speech_types


def is_deprecated(word, all_words, referenced_words=None):
    """
    This is the relevant part for the logic:
    https://github.com/pfstrack/eldamo/blob/master/src/main/webapp/config/query-configs/root-index.xq
    """
    if referenced_words is None:
        referenced_words = []
    if word.find("deprecated") is not None:
        return True
    if word.get("mark") == "|":
        return True
    if word.get("mark") == "-":
        return True
    if word.get("mark") == "‽":
        return True
    ref = word.find("see")
    if ref is not None:
        value = word.get("v")
        if value is None:
            return False
        if value in referenced_words:
            print("Circular reference detected: ", referenced_words)
            return False
        referenced_words.append(value)
        for word_iter in all_words:
            ref_value = ref.get("v")
            ref_language = ref.get("l")
            iter_value = word_iter.get("v")
            iter_language = word_iter.get("l")
            if iter_value == ref_value and iter_language == ref_language:
                return is_deprecated(word_iter, all_words, referenced_words)
    return False


def is_archaic(word):
    return word.get("mark") == "†"


def filtered_words(args, language_ids, speech_types_to_exclude, words):
    filtered = [word for word in words if word.get("l") in language_ids]
    if args.neo and not args.include_deprecated:
        filtered = [word for word in filtered if not is_deprecated(word, filtered)]
    if not args.include_archaic:
        filtered = [word for word in filtered if not is_archaic(word)]
    filtered = [word for word in filtered if word.get("speech") not in speech_types_to_exclude]
    return filtered


def print_parts_of_speech(filtered_words):
    included_speech_values = [word.get("speech") for word in filtered_words]
    included_speech_values = list(set(included_speech_values))  # Remove duplicates
    included_speech_values.sort()
    print("Collected cards of the following part of speech types:\n", included_speech_values)

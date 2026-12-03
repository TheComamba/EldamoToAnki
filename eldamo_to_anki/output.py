import os

DELIMITER = "|"
OUTPUT_DIR = "output"


def format_word(word):
    tolkienian = word.get("tolkienian_word")
    extra_info = word.get("extra_info")
    english = word.get("english_word")
    part_of_speech = word.get("part_of_speech")

    formatted_word = f"{tolkienian}"
    if extra_info is not None:
        formatted_word += f" ({extra_info})"
    formatted_word += f"{DELIMITER}"
    formatted_word += f"{english}"
    if part_of_speech is not None:
        formatted_word += f" ({part_of_speech})"
    formatted_word += "\n"

    return formatted_word


def format_words(words):
    formatted_words = []
    for word in words:
        formatted_word = format_word(word)
        if formatted_word is not None:
            formatted_words.append(formatted_word)
    formatted_words.sort()
    return formatted_words


def write_to_file(args, languages, words):
    language_name = languages[0].get("name")
    if args.neo:
        language_name = "Neo-" + language_name
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
    filename = OUTPUT_DIR + "/" + language_name + ".txt"

    with open(filename, "w") as f:
        for word in words:
            f.write(word)

    print("Written output to ", filename)

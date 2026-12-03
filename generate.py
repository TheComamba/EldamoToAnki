import argparse

from eldamo_to_anki.conversion import words_to_maps
from eldamo_to_anki.data import ensure_endamo_data, read_categories, read_endamo_data
from eldamo_to_anki.deduplication import remove_duplications
from eldamo_to_anki.filtering import (
    filtered_words,
    get_speech_types_to_exclude,
    print_parts_of_speech,
)
from eldamo_to_anki.languages import get_languages_to_generate
from eldamo_to_anki.output import format_words, write_to_file


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate text files that are easily imported with Anki."
    )
    parser.add_argument("language", type=str, help="Language to generate")
    parser.add_argument(
        "--neo",
        action="store_true",
        default=False,
        help=(
            "Assemble Neo-Eldarin lists, drawing from words invented by Tolkien throughout his "
            "life as well as fan-invented words"
        ),
    )
    parser.add_argument(
        "--individual-names",
        action="store_true",
        default=False,
        help="Include names of individuals and places",
    )
    parser.add_argument(
        "--collective-names",
        action="store_true",
        default=False,
        help="Include names for collective people",
    )
    parser.add_argument(
        "--proper-names", action="store_true", default=False, help="Include proper names"
    )
    parser.add_argument("--phrases", action="store_true", default=False, help="Include phrases")
    parser.add_argument(
        "--include-archaic",
        action="store_true",
        default=False,
        help="Include words marked as archaic",
    )
    parser.add_argument(
        "--include-origin",
        action="store_true",
        default=False,
        help="Include the linguistic origin of the word in the card",
    )
    parser.add_argument(
        "--include-deprecated",
        action="store_true",
        default=False,
        help="Include words that Paul Strack has marked as deprecated in neo lists",
    )
    parser.add_argument(
        "--check-for-updates",
        action="store_true",
        default=False,
        help="Forces a re-download of the Eldamo database",
    )
    parser.add_argument("--verbose", action="store_true", default=False, help="Print more output")

    return parser.parse_args(argv)


def main(args):
    languages = get_languages_to_generate(args)
    print(
        "Generating cards for the following languages: ", [lang.get("name") for lang in languages]
    )
    language_ids = [lang.get("id") for lang in languages]
    speech_types_to_exclude = get_speech_types_to_exclude(args)

    ensure_endamo_data(args)
    root = read_endamo_data()
    if root is None:
        raise ValueError("Could not read Eldamo data")

    categories = read_categories(root)
    words = root.findall(".//word")

    filtered = filtered_words(args, language_ids, speech_types_to_exclude, words)
    if args.verbose:
        print_parts_of_speech(filtered)

    word_maps = words_to_maps(filtered, categories, args)

    word_maps = remove_duplications(word_maps)
    if args.verbose:
        print("Collected ", len(word_maps), " cards")

    formatted_words = format_words(word_maps)

    write_to_file(args, languages, formatted_words)


if __name__ == "__main__":
    args = parse_args()
    main(args)

SUPPORTED_LANGUAGES = []
ADUNAIC = {"id": "ad", "name": "Adunaic"}
SUPPORTED_LANGUAGES.append(ADUNAIC)
BLACK_SPEECH = {"id": "bs", "name": "Black-Speech"}
SUPPORTED_LANGUAGES.append(BLACK_SPEECH)
EARLY_NOLDORIN = {"id": "en", "name": "Early-Noldorin", "marker": "ᴱN"}
SUPPORTED_LANGUAGES.append(EARLY_NOLDORIN)
EARLY_QUENYA = {"id": "eq", "name": "Early-Quenya", "marker": "ᴱQ"}
SUPPORTED_LANGUAGES.append(EARLY_QUENYA)
GNOMISH = {"id": "g", "name": "Gnomish", "marker": "G"}
SUPPORTED_LANGUAGES.append(GNOMISH)
KHUZDUL = {"id": "kh", "name": "Khuzdul"}
SUPPORTED_LANGUAGES.append(KHUZDUL)
NOLDORIN = {"id": "n", "name": "Noldorin", "marker": "N"}
SUPPORTED_LANGUAGES.append(NOLDORIN)
PRIMITIVE = {"id": "p", "name": "Primitive"}
SUPPORTED_LANGUAGES.append(PRIMITIVE)
NEO_PRIMITIVE = {"id": "np", "name": "Neo-Primitive"}
SUPPORTED_LANGUAGES.append(NEO_PRIMITIVE)
MIDDLE_QUENYA = {"id": "mq", "name": "Middle-Quenya", "marker": "ᴹQ"}
SUPPORTED_LANGUAGES.append(MIDDLE_QUENYA)
QUENYA = {"id": "q", "name": "Quenya", "marker": "Q"}
SUPPORTED_LANGUAGES.append(QUENYA)
NEO_QUENYA = {"id": "nq", "name": "Neo-Quenya", "marker": "ᴺQ"}
SUPPORTED_LANGUAGES.append(NEO_QUENYA)
SINDARIN = {"id": "s", "name": "Sindarin", "marker": "S"}
SUPPORTED_LANGUAGES.append(SINDARIN)
NEO_SINDARIN = {"id": "ns", "name": "Neo-Sindarin", "marker": "ᴺS"}
SUPPORTED_LANGUAGES.append(NEO_SINDARIN)
TELERIN = {"id": "t", "name": "Telerin"}
SUPPORTED_LANGUAGES.append(TELERIN)


def get_languages_to_generate(args):
    languages = []
    is_supported = False
    for language in SUPPORTED_LANGUAGES:
        if (
            args.language.lower() == language["id"].lower()
            or args.language.lower() == language["name"].lower()
        ):
            is_supported = True
            languages.append(language)
            break

    if not is_supported:
        raise ValueError(f"Unsupported language: {args.language}")

    if args.neo:
        if languages[0] == PRIMITIVE:
            languages.append(NEO_PRIMITIVE)
        elif languages[0] == QUENYA:
            languages.append(NEO_QUENYA)
            languages.append(MIDDLE_QUENYA)
        elif languages[0] == SINDARIN:
            languages.append(NEO_SINDARIN)
            languages.append(NOLDORIN)
        else:
            raise ValueError(f"Neo lists are not supported for {languages[0]['name']}")
    return languages


def is_quenya(word):
    is_eq = word.get("language") == EARLY_QUENYA.get("id")
    is_mq = word.get("language") == MIDDLE_QUENYA.get("id")
    is_q = word.get("language") == QUENYA.get("id")
    is_nq = word.get("language") == NEO_QUENYA.get("id")
    return is_eq or is_mq or is_q or is_nq

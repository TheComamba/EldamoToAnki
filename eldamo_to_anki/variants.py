import re

MARKERS = ["*", "?"]
MARKER_PATTERN = r"[\*\?]"
DIACRITIC_REPLACEMENTS = [
    ("â", "á"),
    ("Â", "Á"),
    ("ê", "é"),
    ("Ê", "É"),
    ("î", "í"),
    ("Î", "Í"),
    ("ô", "ó"),
    ("Ô", "Ó"),
    ("û", "ú"),
    ("Û", "Ú"),
    ("ŷ", "ý"),
    ("Ŷ", "Ý"),
    ("ä", "a"),
    ("Ä", "A"),
    ("ë", "e"),
    ("Ë", "E"),
    ("ï", "i"),
    ("Ï", "I"),
    ("ö", "o"),
    ("Ö", "O"),
    ("ü", "u"),
    ("Ü", "U"),
    ("ÿ", "y"),
    ("Ÿ", "Y")
]

SORTED_MARKERS = ['!', '*', '?', '†', '(lit.)', '(orig.)']

def is_contained_in_variants(word, variant):
    if word == variant:
        return False

    is_variant = "(" in variant and ")" in variant
    has_marker = any(marker in word for marker in MARKERS)
    has_diacritic = any(diacritic[0] in variant for diacritic in DIACRITIC_REPLACEMENTS)
    wordContainsUppercase = word != word.lower()
    variantContainsUppercase = variant != variant.lower()
    casingIsDifferent = wordContainsUppercase != variantContainsUppercase
    if not is_variant and not has_marker and not has_diacritic and not casingIsDifferent:
        return False

    if casingIsDifferent:
        variant = variant.lower()

    if has_diacritic:
        for diacritic in DIACRITIC_REPLACEMENTS:
            word = word.replace(diacritic[0], diacritic[1])
            variant = variant.replace(diacritic[0], diacritic[1])

    if has_marker:
        word = re.sub(MARKER_PATTERN, '', word)

    if is_variant:
        longer_variant = variant.replace("(", "").replace(")", "")
        shorter_variant = re.sub(r'\(.*?\)', '', variant).strip()
        return word == longer_variant or word == shorter_variant
    else:
        return word == variant

def translations_sorter(x):
    primary_sorting_criterium = 0
    for (index, marker) in enumerate(SORTED_MARKERS):
        if marker in x:
            primary_sorting_criterium = index + 1
    return (primary_sorting_criterium, x)

def remove_duplicate_translations(words):
    deduped = words.copy()
    for word in words:
        for variant in words:
            if is_contained_in_variants(word, variant) and word in deduped:
                deduped.remove(word)
    deduped = list(set(deduped))
    deduped.sort(key=translations_sorter)
    return deduped

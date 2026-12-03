from eldamo_to_anki.variants import remove_duplicate_translations

def find_tolkienian_duplicates(all_words, word_input):
    duplicates = []
    for word_iter in all_words:
        if are_tolkienian_duplicates(word_input, word_iter):
            duplicates.append(word_iter)
    return duplicates

def are_tolkienian_duplicates(word1, word2):
    if word1.get("tolkienian_word") is None or word2.get("tolkienian_word") is None:
        return False
    if word1.get("extra_info") != word2.get("extra_info"):
        return False
    tw1 = word1.get("tolkienian_word")
    tw2 = word2.get("tolkienian_word")
    if tw1 == tw2:
        return True
    else:
        return False

def find_english_duplicates(all_words, word_input):
    duplicates = []
    for word_iter in all_words:
        if are_english_duplicates(word_input, word_iter):
            duplicates.append(word_iter)
    return duplicates

def are_english_duplicates(word1, word2):
    if word1.get("english_word") is None or word2.get("english_word") is None:
        return False
    if word1.get("part_of_speech") != word2.get("part_of_speech"):
        return False
    ew1 = word1.get("english_word")
    ew2 = word2.get("english_word")
    UNCERTAINTY_MARKERS = ["*", "?"]
    for marker in UNCERTAINTY_MARKERS:
        ew1 = ew1.replace(marker, "")
        ew2 = ew2.replace(marker, "")
    if ew1 == ew2:
        return True
    else:
        return False

def is_field_same_for_all(duplicates, field):
    for word in duplicates:
        if word.get(field) != duplicates[0].get(field):
            return False
    return True

def field_exists_for_all_true_duplicates(duplicates, field, word_to_compare_to):
    for word in duplicates:
        if word["english_word"] != word_to_compare_to["english_word"]:
            continue
        if word["tolkienian_word"] != word_to_compare_to["tolkienian_word"]:
            continue
        if word.get(field) is None:
            return False
    return True

def add_uniqueness_via_field(duplicates, field):
    for word in duplicates:
        field_breaks_duplication = not is_field_same_for_all(duplicates, field)
        if field_breaks_duplication and field_exists_for_all_true_duplicates(duplicates, field, word):
            if word.get("extra_info") is None:
                word["extra_info"] = ""
            else:
                word["extra_info"] += ", "
            word["extra_info"] += word.get(field)

def invalidate_word(word):
    word["tolkienian_word"] = None
    word["english_word"] = None

def merge_duplicates(duplicates, field_to_merge):
    values_to_merge = [word.get(field_to_merge) for word in duplicates if word.get(field_to_merge) is not None]
    values_to_merge = remove_duplicate_translations(values_to_merge)

    merged_values = "; ".join(values_to_merge)

    for i in range(0, len(duplicates)):
        if i == 0:
            duplicates[i][field_to_merge] = merged_values
        else:
            invalidate_word(duplicates[i])

def make_tolkienian_duplicates_unique(duplicates):
    add_uniqueness_via_field(duplicates, "part_of_speech")
    duplicates = find_tolkienian_duplicates(duplicates, duplicates[0])
    add_uniqueness_via_field(duplicates, "category")
    duplicates = find_tolkienian_duplicates(duplicates, duplicates[0])

    if len(duplicates) > 1:
        merge_duplicates(duplicates, "english_word")

def is_extra_info_necessary(word_with_extra_info, all_words):
    duplicates = [word for word in all_words if word.get("tolkienian_word") == word_with_extra_info.get("tolkienian_word")]
    duplicates = [word for word in duplicates if word.get("english_word") != word_with_extra_info.get("english_word")]
    return len(duplicates) > 0

def remove_unnecessary_extra_info(all_words):
    for word in all_words:
        hasExtraInfo = word.get("extra_info") is not None
        if hasExtraInfo and not is_extra_info_necessary(word, all_words):
            word["extra_info"] = None

def remove_duplications(all_words):
    for word in all_words:
        if word.get("tolkienian_word") is None:
            continue
        tolkienian_duplicates = find_tolkienian_duplicates(all_words, word)
        if len(tolkienian_duplicates) > 1:
            make_tolkienian_duplicates_unique(tolkienian_duplicates)
        english_duplicates = find_english_duplicates(all_words, word)
        if len(english_duplicates) > 1:
            merge_duplicates(english_duplicates, "tolkienian_word")
    all_words = [word for word in all_words if word.get("tolkienian_word") is not None]
    remove_unnecessary_extra_info(all_words)
    return all_words

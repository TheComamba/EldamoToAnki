# Eldamo To Anki

Takes the marvellous wordlist from [eldamo.org][eldamo] and converts it into input digestable by Anki.

# Usage

The decks for [Neo-Quenya][neo-quenya] and [Neo-Sindarin][neo-sindarin] based on the lists in this repository can be found on Anki (unless they get deleted because they do not receive enough downloads).

## Updating your deck

Anki only ever adds or updates notes when importing; it never removes any. To update your Neo-Quenya or Neo-Sindarin deck to a new version:

1. Download the corresponding file from [`anki_exports`](anki_exports) and import it into Anki (File → Import). Choose your existing deck and make sure "Existing notes" is set to "Update". The file carries the identifiers of the notes, so your existing notes are updated in place and keep their learning progress.
2. Words that were removed from the list are kept in the file, tagged as `EldamoToAnki::deprecated`. To get rid of them, open the browser, search for `tag:EldamoToAnki::deprecated`, select all notes, and suspend or delete them. Suspending is reversible: if a word ever comes back, it loses the tag again, and you can unsuspend it.

If you downloaded the deck from AnkiWeb, the same steps apply.

Some lists can be found in the [`output`][output] folder of this repository. They are ready to be imported. They do not include any names, phrases, or archaïc words. The Neo-Quenya and Neo-Sindarin lists do not include deprecated words.

The lists are:
- [Adunaic](https://github.com/TheComamba/EldamoToAnki/blob/main/output/Adunaic.txt) (ca. 180 cards)
- [Black Speech](https://github.com/TheComamba/EldamoToAnki/blob/main/output/Black-Speech.txt) (ca. 40 cards)
- [Early Noldorin](https://github.com/TheComamba/EldamoToAnki/blob/main/output/Early-Noldorin.txt) (ca. 700 cards)
- [Early Quenya](https://github.com/TheComamba/EldamoToAnki/blob/main/output/Early-Quenya.txt) (ca. 3000 cards)
- [Gnomish](https://github.com/TheComamba/EldamoToAnki/blob/main/output/Gnomish.txt) (ca. 2600 cards)
- [Khuzdul](https://github.com/TheComamba/EldamoToAnki/blob/main/output/Khuzdul.txt) (ca. 40 cards)
- [Middle Quenya](https://github.com/TheComamba/EldamoToAnki/blob/main/output/Middle-Quenya.txt) (ca. 2100 cards)
- [Noldorin](https://github.com/TheComamba/EldamoToAnki/blob/main/output/Noldorin.txt) (ca. 1200 cards)
- [Primitive Elvish](https://github.com/TheComamba/EldamoToAnki/blob/main/output/Primitive.txt) (ca. 800 cards)
- [Neo-Primitive Elvish](https://github.com/TheComamba/EldamoToAnki/blob/main/output/Neo-Primitive.txt) (ca. 800 cards)
- [Quenya](https://github.com/TheComamba/EldamoToAnki/blob/main/output/Quenya.txt) (ca. 2200 cards)
- [Neo-Quenya](https://github.com/TheComamba/EldamoToAnki/blob/main/output/Neo-Quenya.txt) (ca. 6100 cards)
- [Sindarin](https://github.com/TheComamba/EldamoToAnki/blob/main/output/Sindarin.txt) (ca. 1200 cards)
- [Neo-Sindarin](https://github.com/TheComamba/EldamoToAnki/blob/main/output/Neo-Sindarin.txt) (ca. 3200 cards)
- [Telerin](https://github.com/TheComamba/EldamoToAnki/blob/main/output/Telerin.txt) (ca. 200 words)

Thanks to the very structured [input data][eldamo-data] curated by [Paul Strack][pfstrack], it is extremely easy to add more languages to that list. Just drop me an issue and I'll do that for you.

If you want to curate your own version of a list you can use the [`generate.py`][generate.py] script to do that. It is called from the command line via:
```
python3 generate.py <language>
```
Depending on your Python install, the first command may be `py` or `python` instead. The script needs the [`requests`](https://pypi.org/project/requests/) package (`pip install requests`). Alternatively, use `_scripts/run.sh <language>` (see [Development](#development)), which takes care of that for you.

For the `<language>` argument, type the name of the language, or its id (usually its first letter).

You can add optional arguments:
- `--neo`: Assemble Neo-Eldarin lists, drawing from words invented by Tolkien from the 1930s onwards, as well as fan-invented words.
- `--individual-names`: Include names of individuals and places.
- `--collective-names`: Include names for collective people.
- `--proper-names`: Include proper names.
- `--phrases`: Include phrases.
- `--include-archaic`: Include words and translations marked as archaïc.
- `--include-origin`: Include the linguistic origin of the word in the card.
- `--include-deprecated`: Include words and translations that Paul Strack has marked as deprecated in neo lists.
- `--check-for-updates`: Forces a re-download of the Eldamo database.
- `--verbose`: Print more output.

You can check out the [`_scripts/generate_all.sh`][generate_all.sh] script for example usages.

[Neo-Quenya](https://eldamo.org/content/language-pages/lang-nq.html) draws from words from (Late) Quenya, Middle Quenya, and fan inventions.

[Neo-Sindarin](https://eldamo.org/content/word-indexes/words-ns.html?neo) draws from words from Sindarin, Noldorin, and fan inventions.

# Development

The developer scripts in `_scripts/` are bash scripts for Linux and macOS. All of them can be called from any directory and use the virtual environment in `.venv/`, which they create on first use.

| Script | Purpose |
|---|---|
| `_scripts/setup.sh` | Create `.venv` and install the project with dev dependencies |
| `_scripts/run.sh [ARGS]` | Run `generate.py` from the repository root, e.g. `_scripts/run.sh Quenya --neo` |
| `_scripts/generate_all.sh [ARGS]` | Regenerate every list in `output/`, then update `anki_exports/` |
| `_scripts/lint.sh [--fix]` | Run ruff (lint + format check); `--fix` applies fixes and reformats |
| `_scripts/test.sh [PYTEST ARGS]` | Run `lint.sh`, then pytest |
| `_scripts/update.sh` | Upgrade all dependencies to the newest allowed versions (only releases at least one day old) |

Shared logic lives in `_scripts/lib/shared.sh`.

## Anki exports

The files in `anki_exports/` are the record of which note has which Anki GUID. [`update_anki_exports.py`](update_anki_exports.py) brings them in line with `output/`, and is run by `generate_all.sh`. Every old note is paired with at most one new card, in passes: identical front and back, identical front, identical back, and finally a fuzzy match. The fuzzy match needs a nearly identical Tolkienian spelling plus a shared gloss, or an identical spelling plus the same part of speech. Paired notes keep their GUID and get the new content. New cards get a GUID derived from their content. Unpaired old notes stay in the file, tagged `EldamoToAnki::deprecated`, and are revived if a later version brings them back. The script prints every change, so fuzzy matches can be checked afterwards.

To release a new version, run `_scripts/generate_all.sh`, import the updated `anki_exports` files into your own collection as described above, and share the deck. Deprecated notes have to stay in the shared deck, so that users who import it receive the tag.

# Design Decisions

In the simplest case, the generated words are given without any further adjustments for the Tolkienian language. The English translation lists the part of speech:

> corto|circle (n)
>
> costaima|debatable (adj)

If a word is listed with a dedicated word stem, that stem is appended in parentheses:

> oron (oront-)|mountain (n)

Some words have several translation. The script tries to make the Tolkienian side unique, first by checking if the part of speech will do that:

> cuiva (adj)|awake (adj)
>
> cuiva (n)|animal (n)

If this does not suffice to make the words unique, and if a category is provided for that word, then the latter is used instead:

> au (Mind and Thought)|if only (adv)
>
> au (Spatial Relations)|away, off, not here (of position) (adv)

Finally, if this doesn't help as well, the translations are merged into one:

> hyarna|compact, compressed; southern (adj)

This last step is also true for English words with several Tolkienian translations:

> artatúrë; ohérë|government (n)

Some Tolkienian words are listed with variant versions. The script recognises this and treats them as a single word, so the inputs `lá` and `(a)lá` are listed as one:

> (a)lá|yes (interj)

Some English translations are prepended with the marker `*` or `?`, denoting some uncertainty. These markers are retained, unless the word is listed more than once, and at least one translation does not have this marker:

> canya-|?to command (vb)

Several words are provided with additional information on the spelling in Tengwar, if it deviates from the default. This information is appended in brackets:

> isilmë [þ]|moonlight (n)
>
> nairë [ñ-]|space (as a physical dimension) (n)

## Special Treatment for Quenya

The list also contains some archaïc words which still incorporate the old spelling. To reduce duplicated information, the script recognises these and derives the Tengwar annotations. Since this treatment needs to happen on a per language and per sound basis, it is currently implemented only for my personal use-case (Neo-)Quenya. The relevant linguistic information is taken from the [Eldamo Quenya course](https://eldamo.org/intro-quenya/eldamo-intro-quenya-03.html#c3-1-2).

Any `þ` is replaced with `s`, so `minaþurië` becomes:

> minasurië [þ]|enquiry (n)

Initial `ñ-` is replaced with `n-`, turning `ñwalmë` into:

> nwalmë [ñ-]|torment (n)

The rules for `w` [are more complicated](https://eldamo.org/content/words/word-3625908403.html). Any `w` following a consonant or the diphthongs `ai` or `oi` is retained, any other `w` is replaced with `v`.

Because the archaïc `w`-origin of `v` [is *not* represented in Tengwar](https://eldamo.org/intro-quenya/eldamo-intro-quenya-03.html#c3-1-2-2), it is also *not* included in the output:

> artanwa|award (n)
>
> maiwë|gull (n)
>
> oiwa|glossy (adj)
>
> lassevinta|leaf fall, autumn, *(lit.) leaf blowing (n)
>
> vilya|air, sky (n)

The latin transcription of Quenya words changed throughout Tolkiens life. The script makes several replacements to normalise the spelling:
- `kw` and standalone `q` become `qu`.
- `ks` becomes `x`.
- `k` in other positions becomes `c`.
- the non-diphthong vowel combinations are spelled `ëa`, `ëo`, `ië` and `öa`.
- a trailing `e` becomes `ë`.

# Acknowledgments

Almost all the credit here goes to [Paul Strack][pfstrack], maintainer of the [Eldamo website][eldamo] and [database][eldamo-data]. They gathered all canonical Tolkienian words in one place, collected thousands of fan-made extensions, and organised it all in the structured xml format. Finding this database made writing this script pure bliss.

[eldamo]: https://eldamo.org/
[eldamo-data]: https://github.com/pfstrack/eldamo/tree/master/src/data
[pfstrack]: https://github.com/pfstrack
[generate.py]: https://github.com/TheComamba/EldamoToAnki/blob/main/generate.py
[generate_all.sh]: https://github.com/TheComamba/EldamoToAnki/blob/main/_scripts/generate_all.sh
[output]: https://github.com/TheComamba/EldamoToAnki/tree/main/output
[neo-quenya]: https://ankiweb.net/shared/info/1556726257
[neo-sindarin]: https://ankiweb.net/shared/info/1398531602?cb=1717323372536

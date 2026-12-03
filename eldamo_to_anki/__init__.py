"""Converts the Eldamo word list into text files that can be imported into Anki.

The pipeline, in order:
    data            download and parse the Eldamo XML
    filtering       select the XML word elements to include
    conversion      turn word elements into word maps (one per translation)
    transformations clean up and annotate the text of a single word map
    deduplication   merge or disambiguate cards that would collide
    variants        decide which spellings of a merged translation are redundant
    output          format the cards and write them to disk
"""

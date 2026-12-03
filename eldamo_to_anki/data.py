import os
import xml.etree.ElementTree as ElementTree

import requests

INPUT_URL = "https://github.com/pfstrack/eldamo/raw/master/src/data/eldamo-data.xml"
INPUT_FILE = "input/eldamo-data.xml"


def ensure_endamo_data(args):
    dir_name = os.path.dirname(INPUT_FILE)

    if not os.path.exists(dir_name):
        os.makedirs(dir_name)

    if not os.path.exists(INPUT_FILE) or args.check_for_updates:
        print("Downloading Eldamo data from ", INPUT_URL, "...")
        response = requests.get(INPUT_URL)
        with open(INPUT_FILE, "wb") as file:
            file.write(response.content)


def read_endamo_data():
    try:
        tree = ElementTree.parse(INPUT_FILE)
        root = tree.getroot()
        return root
    except FileNotFoundError:
        print(f"File {INPUT_FILE} not found.")
        return None


def read_categories(root):
    category_entries = root.findall(".//cat-group")
    return [{"id": cat.get("id"), "label": cat.get("label")} for cat in category_entries]


def debug_print_word(word):
    element_string = ElementTree.tostring(word, encoding="utf-8").decode("utf-8")
    print(element_string)

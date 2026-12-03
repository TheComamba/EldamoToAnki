import xml.etree.ElementTree as ET


def dict_to_xml(tag, d):
    elem = ET.Element(tag)
    for key, val in d.items():
        if isinstance(val, dict):
            elem.append(dict_to_xml(key, val))
        elif isinstance(val, list):
            for subdict in val:
                elem.append(dict_to_xml(key, subdict))
        else:
            elem.set(key, str(val))
    return elem


def list_to_xml(list):
    root = ET.Element("words")
    for d in list:
        root.append(dict_to_xml("word", d))
    return ET.ElementTree(root)

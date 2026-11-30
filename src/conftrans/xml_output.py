"""Формирование XML из вычисленных значений."""

import xml.etree.ElementTree as ET


def append_value(parent, value):
    """Добавить число или рекурсивно сформировать массив."""
    if isinstance(value, int):
        ET.SubElement(parent, 'number').text = str(value)
        return
    node = ET.SubElement(parent, 'array')
    for item in value:
        append_value(node, item)


def to_xml(values):
    """Сформировать XML-документ с единым корнем."""
    root = ET.Element('config')
    for value in values:
        append_value(root, value)
    ET.indent(root, space='  ')
    return ET.tostring(root, encoding='unicode', xml_declaration=True)

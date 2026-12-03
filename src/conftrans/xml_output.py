"""Формирование XML из вычисленных значений."""

import xml.etree.ElementTree as et


def append_value(parent, value):
    """Добавить число или рекурсивно сформировать массив."""
    if isinstance(value, int):
        et.SubElement(parent, 'number').text = str(value)
        return
    node = et.SubElement(parent, 'array')
    for item in value:
        append_value(node, item)


def to_xml(values):
    """Сформировать XML-документ с единым корнем."""
    root = et.Element('config')
    for value in values:
        append_value(root, value)
    et.indent(root, space='  ')
    return et.tostring(root, encoding='unicode', xml_declaration=True)

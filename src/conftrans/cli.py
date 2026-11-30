"""Интерфейс командной строки."""

import argparse
import sys
from pathlib import Path

from .errors import TranslationError
from .parser import parse
from .xml_output import to_xml

SUCCESS = 0
FAILURE = 1


def main(argv=None):
    """Прочитать файл, вывести XML или диагностику в stderr."""
    parser = argparse.ArgumentParser(description='Транслятор в XML')
    parser.add_argument('-i', '--input', required=True, type=Path,
                        help='Путь к входному файлу')
    args = parser.parse_args(argv)
    try:
        source = args.input.read_text(encoding='utf-8')
        result = to_xml(parse(source))
    except (OSError, UnicodeError, TranslationError, RecursionError) as exc:
        print(f'Ошибка: {exc}', file=sys.stderr)
        return FAILURE
    print(result)
    return SUCCESS

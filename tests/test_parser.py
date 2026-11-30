"""Проверки грамматики и вычислений."""

import unittest

from conftrans.errors import TranslationError
from conftrans.parser import parse


class ParserTests(unittest.TestCase):
    """Проверки корректных и ошибочных конструкций."""

    def test_values(self):
        """Числа, пустые и вложенные массивы, пробельные символы."""
        cases = {
            '0': [0], '123': [123], '[]': [[]],
            '[1 [2 []] 3]': [[1, [2, []], 3]],
            '1\n\t2': [1, 2], '': [],
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertEqual(parse(source), expected)

    def test_constants(self):
        """Объявления и вычисления в порядке появления."""
        cases = {
            'var A = 1;': [],
            'var ABC = 12; |ABC|': [12],
            'var A = [1 2]; |A|': [[1, 2]],
            'var A = 1; var B = |A 2 +|; |B|': [3],
            'var A = [|1 2 +|]; [|A|]': [[[3]]],
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertEqual(parse(source), expected)

    def test_operations(self):
        """Все операции, порядок операндов и вложенность."""
        cases = {
            '|1 2 +|': [3], '|7 3 mod()|': [1],
            '|1 2 + 3 +|': [6], '|2 7 mod()|': [2],
            '|[1] [2 [3]] concat()|': [[1, 2, [3]]],
            '|[] [] concat()|': [[]],
            '[|2 3 +| [|8 3 mod()|]]': [[5, [2]]],
            '|[|1 2 +|] [4] concat()|': [[3, 4]],
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertEqual(parse(source), expected)

    def test_syntax_errors(self):
        """Недопустимые токены и незакрытые конструкции."""
        cases = ['-1', '1.5', '[1, 2]', '[1', 'var a = 1;',
                 'var A1 = 1;', 'var A = 1', 'var A 1;',
                 '|1 2 *|', '|1 2 +', '||', 'ABC', '"text"']
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(TranslationError, 'строка'):
                    parse(source)

    def test_semantic_errors(self):
        """Ошибки таблицы констант, стека и типов."""
        cases = ['|A|', 'var A = |A|;', 'var A = 1; var A = 2;',
                 '|1 +|', '|1 2|', '|1 0 mod()|', '|[] 1 +|',
                 '|1 [] mod()|', '|1 2 concat()|', '|[] 2 concat()|']
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaises(TranslationError):
                    parse(source)

    def test_isolation(self):
        """Константы не переходят между запусками разбора."""
        parse('var A = 1;')
        with self.assertRaises(TranslationError):
            parse('|A|')

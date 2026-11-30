"""Интеграционные проверки CLI и XML."""

import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from conftrans.xml_output import to_xml

ROOT = Path(__file__).resolve().parents[1]
SUCCESS = 0


def invoke(*args):
    """Запустить приложение в отдельном процессе."""
    env = dict(os.environ, PYTHONPATH=str(ROOT / 'src'))
    return subprocess.run(
        [sys.executable, '-m', 'conftrans', *map(str, args)],
        env=env, capture_output=True, text=True, encoding='utf-8',
        errors='replace', check=False,
    )


class CliTests(unittest.TestCase):
    """Проверки выходного формата и кодов завершения."""

    def test_xml(self):
        """XML сохраняет структуру и порядок элементов."""
        root = ET.fromstring(to_xml([0, [1, []]]))
        self.assertEqual(root.tag, 'config')
        self.assertEqual(root[0].text, '0')
        self.assertEqual(root[1][0].text, '1')
        self.assertEqual(root[1][1].tag, 'array')
        self.assertEqual(list(root[1][1]), [])

    def test_examples(self):
        """Три предметные области совпадают с эталонным XML."""
        for path in sorted((ROOT / 'examples').glob('*.conf')):
            with self.subTest(path=path):
                result = invoke('--input', path)
                self.assertEqual(result.returncode, SUCCESS)
                self.assertEqual(result.stderr, '')
                expected = path.with_suffix('.xml').read_text('utf-8')
                self.assertEqual(result.stdout.strip(), expected.strip())

    def test_missing_file(self):
        """Несуществующий файл не даёт XML."""
        with tempfile.TemporaryDirectory() as directory:
            result = invoke('-i', Path(directory) / 'missing.conf')
        self.assertNotEqual(result.returncode, SUCCESS)
        self.assertEqual(result.stdout, '')
        self.assertTrue(result.stderr)

    def test_bad_input(self):
        """Ошибки разбора, вычислений и кодировки."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'bad.conf'
            for source in (b'[1', b'|1 0 mod()|', b'\xff'):
                with self.subTest(source=source):
                    path.write_bytes(source)
                    result = invoke('-i', path)
                    self.assertNotEqual(result.returncode, SUCCESS)
                    self.assertEqual(result.stdout, '')
                    self.assertTrue(result.stderr)

    def test_arguments(self):
        """Обязательный ключ и справка."""
        self.assertNotEqual(invoke().returncode, SUCCESS)
        self.assertEqual(invoke('--help').returncode, SUCCESS)

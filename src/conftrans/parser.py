"""Синтаксический разбор и вычисление констант."""

from pathlib import Path

from lark import Lark, Transformer, UnexpectedInput
from lark.exceptions import VisitError

from .errors import TranslationError
from .operations import evaluate

GRAMMAR = Path(__file__).with_name('grammar.lark')
PARSER = Lark(GRAMMAR.read_text(encoding='utf-8'), parser='lalr')


class Evaluator(Transformer):
    """Преобразовать дерево разбора в вычисленные значения."""

    def __init__(self):
        """Создать независимую таблицу констант."""
        super().__init__()
        self.constants = {}

    def number(self, items):
        """Преобразовать числовой токен."""
        return int(items[0])

    def array(self, items):
        """Собрать массив значений."""
        return list(items)

    def reference(self, items):
        """Получить ранее объявленную константу."""
        name = str(items[0])
        if name not in self.constants:
            raise TranslationError(f'Неизвестная константа: {name}')
        return self.constants[name]

    def operator(self, items):
        """Получить обозначение операции."""
        return str(items[0])

    def expression(self, items):
        """Вычислить постфиксное выражение."""
        return evaluate(items)

    def declaration(self, items):
        """Сохранить константу без вывода объявления."""
        name, value = items
        if name in self.constants:
            raise TranslationError(f'Повторное объявление: {name}')
        self.constants[name] = value
        return None

    def start(self, items):
        """Вернуть только выходные значения."""
        return [item for item in items if item is not None]


def parse(source):
    """Разобрать текст и вычислить значения либо сообщить об ошибке."""
    try:
        return Evaluator().transform(PARSER.parse(source))
    except UnexpectedInput as exc:
        context = exc.get_context(source).rstrip()
        raise TranslationError(
            f'Синтаксическая ошибка: строка {exc.line}, '
            f'столбец {exc.column}\n{context}'
        ) from exc
    except VisitError as exc:
        if isinstance(exc.orig_exc, (TranslationError, ValueError)):
            raise TranslationError(str(exc.orig_exc)) from exc
        raise

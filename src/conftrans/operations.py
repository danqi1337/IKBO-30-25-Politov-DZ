"""Операции над значениями конфигурационного языка."""

from .errors import TranslationError

ZERO = 0
ARITY = 2
ONE = 1


def calculate(operator, left, right):
    """Выполнить бинарную операцию с проверкой типов."""
    if operator == 'concat()':
        if isinstance(left, list) and isinstance(right, list):
            return left + right
        raise TranslationError('concat(): требуются два массива')
    if not isinstance(left, int) or not isinstance(right, int):
        raise TranslationError(f'{operator}: требуются два числа')
    if operator == '+':
        return left + right
    if right == ZERO:
        raise TranslationError('mod(): деление на ноль')
    return left % right


def evaluate(items):
    """Вычислить постфиксное выражение с помощью стека."""
    stack = []
    for item in items:
        if not isinstance(item, str):
            stack.append(item)
            continue
        if len(stack) < ARITY:
            raise TranslationError(f'{item}: недостаточно операндов')
        right = stack.pop()
        left = stack.pop()
        stack.append(calculate(item, left, right))
    if len(stack) != ONE:
        raise TranslationError('Выражение должно давать одно значение')
    return stack.pop()

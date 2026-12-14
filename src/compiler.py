"""Разбор, подстановка констант и запись значений TOML."""

from pathlib import Path

from lark import Lark, UnexpectedInput

PARSER = Lark.open(str(Path(__file__).with_name("config.lark")),
                   parser="lalr")
MAX_INTEGER = 2**63 - 1


def resolve(node, symbols):
    """Вернуть TOML-представление значения с раскрытыми ссылками."""
    if node.data == "array":
        items = (resolve(child, symbols) for child in node.children)
        return "[" + ", ".join(items) + "]"
    token = node.children[0]
    location = f"{token.line}:{token.column}"
    if node.data == "reference":
        if token not in symbols:
            raise ValueError(f"{location}: неизвестная константа {token}")
        return symbols[token]
    number = int(token, 16)
    if number > MAX_INTEGER:
        raise ValueError(f"{location}: число вне диапазона TOML int64")
    return str(number)


def translate(source):
    """Проверить программу и вывести объявления в исходном порядке."""
    try:
        tree = PARSER.parse(source)
    except UnexpectedInput as error:
        position = f"{error.line}:{error.column}"
        context = error.get_context(source).rstrip()
        raise ValueError(
            f"{position}: синтаксическая ошибка\n{context}"
        ) from error
    symbols = {}
    for declaration in tree.children:
        name, value = declaration.children
        if name in symbols:
            raise ValueError(
                f"{name.line}:{name.column}: повторное объявление {name}"
            )
        symbols[name] = resolve(value, symbols)
    return "".join(f"{key} = {val}\n" for key, val in symbols.items())

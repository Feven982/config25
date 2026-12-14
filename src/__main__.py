"""Интерфейс командной строки."""

import argparse
import sys
from pathlib import Path

from .compiler import translate


def main():
    """Прочитать файл и записать результат после успешной проверки."""
    parser = argparse.ArgumentParser(description="Конвертер в TOML")
    parser.add_argument("-i", "--input", type=Path, required=True)
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.input.resolve() == args.output.resolve():
            raise ValueError("Укажите разные файлы для входа и выхода")
        result = translate(args.input.read_text(encoding="utf-8-sig"))
        args.output.write_text(result, encoding="utf-8")
    except (OSError, ValueError, RecursionError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

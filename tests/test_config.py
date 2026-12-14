"""Проверки грамматики, результата TOML и запуска программы."""

import subprocess
import sys
import tomllib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.compiler import translate


class ConfigTests(unittest.TestCase):
    def test_nested(self):
        source = """
        ' строка
        def a_1 = 0XfF; ' после объявления
        def b = (list 0x0 #= скрыто
        def bad = ; =# (list $a_1$ (list)));
        def c = (list $b$ $a_1$);
        """
        result = tomllib.loads(translate(source))
        self.assertEqual(result["c"], [[0, [255, []]], 255])

    def test_invalid(self):
        for source in (
            "defx = 0x1;", "def x = (list0x1);",
            "def A = 0x1;", "def _a = 0x1;", "def a = 12;",
            "def x = 0x;", "def x = 0xg;", "def a = 0x1",
            "def a = (list 0x1;", "def x = $bad$;",
            "def x = $x$;", "def a = 0x1; def a = 0x2;",
            "def a = 0x1; #= unfinished", "def a = $b;",
            "def a = 0x8000000000000000;", "def x = (list 0x1, 0x2);",
        ):
            with self.subTest(source=source), self.assertRaises(ValueError):
                translate(source)

    def test_examples(self):
        expected = {
            "network": ("ports", [80, 443]),
            "palette": ("palette", [[255, 0, 0], [0, 0, 255]]),
            "music": ("tempo_bpm", 120),
        }
        for name, (key, value) in expected.items():
            path = Path("examples", name + ".cfg")
            result = translate(path.read_text(encoding="utf-8"))
            self.assertEqual(tomllib.loads(result)[key], value)

    def test_cli(self):
        with TemporaryDirectory() as folder:
            source = Path(folder, "input.cfg")
            output = Path(folder, "output.toml")
            cmd = [sys.executable, "-m", "src", "-i", source, "-o", output]
            source.write_text("def x = 0xA;", encoding="utf-8-sig")
            subprocess.run(cmd, check=True)
            source.write_text("def x = ;", encoding="utf-8")
            failed = subprocess.run(cmd, capture_output=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn(b"1:9", failed.stderr)
            self.assertEqual(output.read_text().strip(), "x = 10")


"""renderer / converter モジュールのテスト。"""

from __future__ import annotations

import datetime
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from template_generator.converter import Converter
from template_generator.errors import ConversionError, TemplateSyntaxError, ValidationError
from template_generator.renderer import extract_variables, render
from template_generator.validator import flatten


def _render(template: str, data: dict, **kwargs) -> str:
    result, _ = render(template, flatten(data), Converter(), **kwargs)
    return result


class ExtractVariablesTest(unittest.TestCase):
    def test_whitespace_variants_are_same(self) -> None:
        vars_ = extract_variables("{{worker}} {{ worker }} {{   worker   }}")
        self.assertEqual(vars_, ["worker"])

    def test_order_is_preserved(self) -> None:
        vars_ = extract_variables("{{ a }}{{ b }}{{ a }}")
        self.assertEqual(vars_, ["a", "b"])

    def test_dotted_name(self) -> None:
        self.assertEqual(extract_variables("{{ test.result }}"), ["test.result"])

    def test_invalid_name_raises(self) -> None:
        for bad in ("{{ 1title }}", "{{ test-result }}", "{{ user name }}", "{{}}"):
            with self.subTest(bad=bad):
                with self.assertRaises(TemplateSyntaxError):
                    extract_variables(bad)


class RenderTest(unittest.TestCase):
    def test_single_variable(self) -> None:
        self.assertEqual(_render("担当者：{{ worker }}", {"worker": "山田"}), "担当者：山田")

    def test_repeated_variable(self) -> None:
        self.assertEqual(_render("{{ a }}-{{ a }}", {"a": "x"}), "x-x")

    def test_nested_table(self) -> None:
        data = {"document": {"title": "件名"}, "test": {"result": "OK"}}
        out = _render("{{ document.title }}/{{ test.result }}", data)
        self.assertEqual(out, "件名/OK")

    def test_multiline_string(self) -> None:
        data = {"d": "1行目\n2行目"}
        self.assertEqual(_render("{{ d }}", data), "1行目\n2行目")

    def test_empty_string(self) -> None:
        self.assertEqual(_render("備考：{{ note }}", {"note": ""}), "備考：")

    def test_undefined_error(self) -> None:
        with self.assertRaises(ValidationError):
            _render("{{ worker }}", {"target": "x"})

    def test_undefined_keep(self) -> None:
        self.assertEqual(_render("{{ x }}", {}, on_undefined="keep"), "{{ x }}")

    def test_undefined_empty(self) -> None:
        self.assertEqual(_render("a{{ x }}b", {}, on_undefined="empty"), "ab")


class ConverterTest(unittest.TestCase):
    def setUp(self) -> None:
        self.c = Converter()

    def test_int(self) -> None:
        self.assertEqual(self.c.convert(42, "n"), "42")

    def test_float(self) -> None:
        self.assertEqual(self.c.convert(3.14, "n"), "3.14")

    def test_bool(self) -> None:
        self.assertEqual(self.c.convert(True, "b"), "true")
        self.assertEqual(self.c.convert(False, "b"), "false")

    def test_date(self) -> None:
        self.assertEqual(self.c.convert(datetime.date(2026, 7, 20), "d"), "2026-07-20")

    def test_time(self) -> None:
        self.assertEqual(self.c.convert(datetime.time(9, 30), "t"), "09:30:00")

    def test_array_join_default_newline(self) -> None:
        self.assertEqual(self.c.convert(["a", "b", "c"], "arr"), "a\nb\nc")

    def test_array_custom_separator(self) -> None:
        c = Converter(array_separator=", ")
        self.assertEqual(c.convert(["a", "b"], "arr"), "a, b")

    def test_array_of_int(self) -> None:
        self.assertEqual(self.c.convert([1, 2], "arr"), "1\n2")

    def test_nested_array_raises(self) -> None:
        with self.assertRaises(ConversionError):
            self.c.convert([["x"]], "arr")

    def test_table_value_raises(self) -> None:
        with self.assertRaises(ConversionError):
            self.c.convert({"k": "v"}, "tbl")

    def test_strip_newlines(self) -> None:
        c = Converter(strip_newlines=True)
        self.assertEqual(c.convert("\n本文\n", "s"), "本文")


if __name__ == "__main__":
    unittest.main()

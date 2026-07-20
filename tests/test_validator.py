"""validator モジュールのテスト。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from template_generator.errors import ValidationError
from template_generator.validator import find_unused, flatten, validate


class FlattenTest(unittest.TestCase):
    def test_flat(self) -> None:
        self.assertEqual(flatten({"a": "1", "b": 2}), {"a": "1", "b": 2})

    def test_nested(self) -> None:
        data = {"document": {"title": "A", "author": "山田"}, "worker": "田中"}
        self.assertEqual(
            flatten(data),
            {"document.title": "A", "document.author": "山田", "worker": "田中"},
        )

    def test_deeply_nested(self) -> None:
        data = {"a": {"b": {"c": "x"}}}
        self.assertEqual(flatten(data), {"a.b.c": "x"})

    def test_empty_table_ignored(self) -> None:
        self.assertEqual(flatten({"a": {}, "b": "x"}), {"b": "x"})


class ValidateTest(unittest.TestCase):
    def test_undefined_raises(self) -> None:
        with self.assertRaises(ValidationError):
            validate(["worker"], {"target": "x"})

    def test_all_defined_ok(self) -> None:
        warnings = validate(["worker"], {"worker": "山田"})
        self.assertEqual(warnings, [])

    def test_unused_warning(self) -> None:
        warnings = validate(["worker"], {"worker": "山田", "unused": "x"})
        self.assertEqual(len(warnings), 1)
        self.assertIn("unused", warnings[0])

    def test_unused_disabled(self) -> None:
        warnings = validate(["worker"], {"worker": "山田", "unused": "x"}, check_unused=False)
        self.assertEqual(warnings, [])

    def test_find_unused(self) -> None:
        self.assertEqual(find_unused(["a"], {"a": 1, "b": 2}), ["b"])


if __name__ == "__main__":
    unittest.main()

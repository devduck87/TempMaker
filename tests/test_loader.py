"""loader モジュールのテスト。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from template_generator.errors import InputFileError
from template_generator.loader import load_data, load_template


class LoadTemplateTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_reads_utf8(self) -> None:
        path = self.dir / "t.md"
        path.write_text("担当者：{{ worker }}", encoding="utf-8")
        self.assertEqual(load_template(path), "担当者：{{ worker }}")

    def test_strips_bom(self) -> None:
        path = self.dir / "t.md"
        path.write_bytes("﻿# 見出し".encode("utf-8"))
        self.assertEqual(load_template(path), "# 見出し")

    def test_crlf_is_normalized_to_lf(self) -> None:
        path = self.dir / "t.md"
        path.write_bytes("a\r\nb\r\n".encode("utf-8"))
        self.assertEqual(load_template(path), "a\nb\n")

    def test_missing_file_raises(self) -> None:
        with self.assertRaises(InputFileError):
            load_template(self.dir / "none.md")


class LoadDataTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_reads_toml(self) -> None:
        path = self.dir / "d.toml"
        path.write_text('worker = "山田"\n', encoding="utf-8")
        self.assertEqual(load_data(path), {"worker": "山田"})

    def test_missing_file_raises(self) -> None:
        with self.assertRaises(InputFileError):
            load_data(self.dir / "none.toml")

    def test_syntax_error_raises(self) -> None:
        path = self.dir / "bad.toml"
        path.write_text('worker = "山田\n', encoding="utf-8")
        with self.assertRaises(InputFileError):
            load_data(path)


if __name__ == "__main__":
    unittest.main()

"""Markdown・TOMLファイルの読み込み。"""

from __future__ import annotations

import tomllib
from pathlib import Path

from .errors import InputFileError

# UTF-8 BOM
_BOM = "﻿"


def load_template(path: Path) -> str:
    """Markdownテンプレートファイルを読み込み、文字列を返す。

    - UTF-8として読み込む。
    - 先頭にUTF-8 BOMがある場合は除去する。
    - LF/CRLFのどちらの改行コードも受け付ける。
    """
    if not path.exists():
        raise InputFileError(
            f"入力ファイルエラー: テンプレートファイル \"{path}\" が存在しません。"
        )
    if not path.is_file():
        raise InputFileError(
            f"入力ファイルエラー: \"{path}\" はファイルではありません。"
        )
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise InputFileError(
            f"入力ファイルエラー: テンプレートファイル \"{path}\" をUTF-8として"
            f"読み込めません。\n原因: {exc}"
        ) from exc
    except OSError as exc:
        raise InputFileError(
            f"入力ファイルエラー: テンプレートファイル \"{path}\" を読み込めません。\n"
            f"原因: {exc}"
        ) from exc

    if text.startswith(_BOM):
        text = text[len(_BOM):]
    return text


def load_data(path: Path) -> dict:
    """TOMLデータファイルを ``tomllib`` で読み込み、辞書を返す。

    ``tomllib`` はバイナリモードで開く必要がある。
    """
    if not path.exists():
        raise InputFileError(
            f"入力ファイルエラー: TOMLデータファイル \"{path}\" が存在しません。"
        )
    if not path.is_file():
        raise InputFileError(
            f"入力ファイルエラー: \"{path}\" はファイルではありません。"
        )
    try:
        with path.open("rb") as file:
            return tomllib.load(file)
    except tomllib.TOMLDecodeError as exc:
        raise InputFileError(
            f"TOML構文エラー:\nファイル: {path}\n内容: {exc}"
        ) from exc
    except OSError as exc:
        raise InputFileError(
            f"入力ファイルエラー: TOMLデータファイル \"{path}\" を読み込めません。\n"
            f"原因: {exc}"
        ) from exc

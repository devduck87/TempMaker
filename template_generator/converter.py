"""TOML値から文字列への変換。

TOMLの各データ型を、テンプレートへ挿入するための文字列へ変換する。

| TOML型  | Python型             | 出力              |
| ------ | ------------------- | --------------- |
| 文字列    | ``str``             | そのまま            |
| 整数     | ``int``             | 文字列へ変換          |
| 浮動小数点数 | ``float``           | 文字列へ変換          |
| 真偽値    | ``bool``            | ``true``/``false`` |
| 日付     | ``datetime.date``   | ISO形式           |
| 日時     | ``datetime.datetime`` | ISO形式         |
| 時刻     | ``datetime.time``   | ISO形式           |
| 配列     | ``list``            | 区切り文字で結合        |
| テーブル   | ``dict``            | 変換不可（ドット参照専用）   |
"""

from __future__ import annotations

import datetime

from .errors import ConversionError


class Converter:
    """TOML値を文字列へ変換する。

    Parameters
    ----------
    array_separator:
        配列を結合する際の区切り文字。既定は改行。
    strip_newlines:
        文字列の先頭・末尾の改行を除去するかどうか。
        TOMLの複数行文字列で先頭に含まれがちな改行を取り除く用途。
    """

    def __init__(
        self,
        array_separator: str = "\n",
        strip_newlines: bool = False,
    ) -> None:
        self.array_separator = array_separator
        self.strip_newlines = strip_newlines

    def convert(self, value: object, path: str) -> str:
        """``value`` を文字列へ変換する。``path`` はエラーメッセージ用の変数名。"""
        # bool は int のサブクラスなので、int より先に判定する。
        if isinstance(value, bool):
            return "true" if value else "false"

        if isinstance(value, str):
            if self.strip_newlines:
                return value.strip("\r\n")
            return value

        if isinstance(value, int):
            return str(value)

        if isinstance(value, float):
            return str(value)

        # datetime.datetime は datetime.date のサブクラスなので先に判定する。
        if isinstance(value, datetime.datetime):
            return value.isoformat()

        if isinstance(value, datetime.date):
            return value.isoformat()

        if isinstance(value, datetime.time):
            return value.isoformat()

        if isinstance(value, list):
            return self._convert_list(value, path)

        if isinstance(value, dict):
            raise ConversionError(
                f"型変換エラー: 変数 \"{path}\" はテーブルです。\n"
                f"テーブルはそのまま出力できません。"
                f"ドット記法で内部の値を参照してください（例: {path}.項目名）。"
            )

        raise ConversionError(
            f"型変換エラー: 変数 \"{path}\" の型 "
            f"\"{type(value).__name__}\" は文字列へ変換できません。"
        )

    def _convert_list(self, value: list, path: str) -> str:
        """配列を区切り文字で結合する。要素はスカラー値のみ許可する。"""
        parts: list[str] = []
        for index, element in enumerate(value):
            if isinstance(element, (list, dict)):
                raise ConversionError(
                    f"型変換エラー: 配列 \"{path}\" の {index} 番目の要素の型 "
                    f"\"{type(element).__name__}\" は未対応です。\n"
                    f"配列の要素は文字列・数値・真偽値・日付などのスカラー値のみ"
                    f"対応します。"
                )
            parts.append(self.convert(element, f"{path}[{index}]"))
        return self.array_separator.join(parts)

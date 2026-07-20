"""テンプレート変数の抽出と置換。"""

from __future__ import annotations

import re

from .converter import Converter
from .errors import TemplateSyntaxError, ValidationError

# ``{{ ... }}`` を検出する。中身の空白は許容する。
VARIABLE_PATTERN = re.compile(r"\{\{(.*?)\}\}", re.DOTALL)

# 有効な変数名: 先頭は英字またはアンダースコア。以降は英数字・アンダースコア・ドット。
VARIABLE_NAME_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*$")

# 未定義変数の動作モード
UNDEFINED_MODES = ("error", "keep", "empty", "warning")


def _validate_name(raw: str) -> str:
    """変数記法の中身を検証し、正規化した変数名を返す。

    前後の空白を取り除いたうえで、変数名規則に適合するか確認する。
    不正な場合は :class:`TemplateSyntaxError` を送出する。
    """
    name = raw.strip()
    if not name:
        raise TemplateSyntaxError(
            "テンプレート構文エラー: 空の変数記法 \"{{}}\" が使用されています。"
        )
    if not VARIABLE_NAME_PATTERN.match(name):
        raise TemplateSyntaxError(
            f"テンプレート構文エラー: 変数名 \"{name}\" が不正です。\n"
            f"変数名には半角英数字・アンダースコア・ドットのみ使用でき、"
            f"先頭は英字またはアンダースコアとしてください。"
        )
    return name


def extract_variables(template: str) -> list[str]:
    """テンプレート中の変数名を出現順（重複除去）で返す。

    変数記法の検証も行い、不正な記法があれば例外を送出する。
    """
    seen: set[str] = set()
    ordered: list[str] = []
    for match in VARIABLE_PATTERN.finditer(template):
        name = _validate_name(match.group(1))
        if name not in seen:
            seen.add(name)
            ordered.append(name)
    return ordered


def render(
    template: str,
    lookup: dict[str, object],
    converter: Converter,
    on_undefined: str = "error",
) -> tuple[str, list[str]]:
    """テンプレート内の変数を置換し、(生成結果, 警告メッセージ一覧) を返す。

    Parameters
    ----------
    template:
        Markdownテンプレート文字列。
    lookup:
        ドット区切りキー -> 値 に平坦化したTOMLデータ。
    converter:
        値を文字列へ変換する :class:`Converter`。
    on_undefined:
        未定義変数の動作。``error`` / ``keep`` / ``empty`` / ``warning``。
    """
    if on_undefined not in UNDEFINED_MODES:
        raise ValueError(f"未対応の未定義変数モード: {on_undefined}")

    warnings: list[str] = []

    def replace(match: re.Match) -> str:
        name = _validate_name(match.group(1))
        if name in lookup:
            return converter.convert(lookup[name], name)

        # 未定義変数
        if on_undefined == "error":
            raise ValidationError(
                f"エラー: テンプレート変数 \"{name}\" に対応するデータがありません。"
            )
        if on_undefined == "keep":
            return match.group(0)
        if on_undefined == "warning":
            warnings.append(
                f"警告: テンプレート変数 \"{name}\" に対応するデータがないため、"
                f"空文字へ置換しました。"
            )
            return ""
        # empty
        return ""

    result = VARIABLE_PATTERN.sub(replace, template)
    return result, warnings

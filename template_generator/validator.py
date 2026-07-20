"""未定義変数・未使用データの検証。"""

from __future__ import annotations

from .errors import ValidationError


def flatten(data: dict, prefix: str = "") -> dict[str, object]:
    """ネストしたTOMLデータを、ドット区切りキーの平坦な辞書へ変換する。

    テーブル(dict)は再帰的に展開し、末端の値のみをキーへ対応させる。

    例::

        {"document": {"title": "A"}, "worker": "山田"}
        -> {"document.title": "A", "worker": "山田"}
    """
    items: dict[str, object] = {}
    for key, value in data.items():
        path = f"{prefix}{key}"
        if isinstance(value, dict):
            if value:
                items.update(flatten(value, path + "."))
            # 空テーブルは末端の値を持たないため無視する。
        else:
            items[path] = value
    return items


def find_undefined(variables: list[str], lookup: dict[str, object]) -> list[str]:
    """テンプレート変数のうち、データに存在しないものを返す。"""
    return [name for name in variables if name not in lookup]


def find_unused(variables: list[str], lookup: dict[str, object]) -> list[str]:
    """データのうち、テンプレートで使用されていない項目を返す。"""
    used = set(variables)
    return [key for key in lookup if key not in used]


def validate(
    variables: list[str],
    lookup: dict[str, object],
    check_unused: bool = True,
) -> list[str]:
    """未定義変数を検証し、未使用データの警告メッセージ一覧を返す。

    未定義変数が存在する場合は :class:`ValidationError` を送出する。
    未使用データはエラーとせず、警告メッセージとして返す。
    """
    undefined = find_undefined(variables, lookup)
    if undefined:
        names = ", ".join(f'"{name}"' for name in undefined)
        raise ValidationError(
            f"エラー: テンプレート変数 {names} に対応するデータがありません。"
        )

    warnings: list[str] = []
    if check_unused:
        for key in find_unused(variables, lookup):
            warnings.append(
                f"警告: TOML項目 \"{key}\" はテンプレートで使用されていません。"
            )
    return warnings

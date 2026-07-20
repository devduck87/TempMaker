"""コマンドライン処理。

処理手順（仕様書 7.1）:

1. コマンドライン引数を解析する
2. Markdownテンプレートを読み込む
3. TOMLデータファイルを読み込む
4. Markdown内の変数を抽出する
5. TOMLデータを参照可能な形へ変換する
6. 必須変数が存在するか検証する
7. TOML値を文字列へ変換する
8. テンプレート変数を置換する
9. 未使用データを確認する
10. 結果を標準出力またはファイルへ出力する
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from . import __version__
from .converter import Converter
from .errors import OutputError, TemplateGeneratorError
from .loader import load_data, load_template
from .renderer import extract_variables, render
from .validator import flatten, validate

PROG = "main.py"

# 出力改行コードの選択肢 -> 実際の改行文字
_NEWLINES = {
    "lf": "\n",
    "crlf": "\r\n",
    "system": os.linesep,
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=PROG,
        description="Markdownテンプレートへ、TOMLデータを流し込み、定型文を生成する。",
    )
    parser.add_argument("template", metavar="TEMPLATE", help="Markdownテンプレートファイル")
    parser.add_argument("data", metavar="DATA", help="TOMLデータファイル")

    parser.add_argument("-o", "--output", metavar="FILE", help="出力ファイルを指定する")
    parser.add_argument("--force", action="store_true", help="出力ファイルを上書きする")
    parser.add_argument("--check", action="store_true", help="生成せず、検証のみ行う")
    parser.add_argument(
        "--no-unused-warning",
        action="store_true",
        help="未使用データの警告を無効化する",
    )
    parser.add_argument(
        "--show-variables",
        action="store_true",
        help="テンプレート内の変数一覧を表示する",
    )

    # 任意機能
    parser.add_argument(
        "--array-separator",
        metavar="SEP",
        default="\n",
        help="配列を結合する際の区切り文字（既定: 改行）",
    )
    parser.add_argument(
        "--strip-newlines",
        action="store_true",
        help="文字列の先頭・末尾の改行を除去する",
    )
    parser.add_argument(
        "--newline",
        choices=("lf", "crlf", "system"),
        default="system",
        help="出力の改行コード（既定: 実行環境の標準）",
    )
    parser.add_argument(
        "--on-undefined",
        choices=("error", "keep", "empty", "warning"),
        default="error",
        help="未定義変数の動作（既定: error）",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"{PROG} {__version__}",
    )
    return parser


def _warn(message: str) -> None:
    print(message, file=sys.stderr)


def _write_output(text: str, output: str | None, force: bool, newline: str) -> None:
    """生成結果を標準出力またはファイルへ出力する。"""
    # テンプレートは読み込み時にLFへ正規化されているため、
    # 内部表現(\n)を目的の改行コードへ変換する。
    out_text = text.replace("\n", newline)

    if output is None:
        # 標準出力へは、環境依存の改行変換を避けるためバイト列で書き出す。
        sys.stdout.buffer.write(out_text.encode("utf-8"))
        sys.stdout.buffer.flush()
        return

    out_path = Path(output)
    if out_path.exists() and not force:
        raise OutputError(
            f"エラー: 出力ファイル \"{out_path}\" は既に存在します。\n"
            f"上書きする場合は --force を指定してください。"
        )
    try:
        # newline="" とし、write時の追加変換を抑止する（変換済みのため）。
        with out_path.open("w", encoding="utf-8", newline="") as file:
            file.write(out_text)
    except OSError as exc:
        raise OutputError(
            f"出力エラー: 出力ファイル \"{out_path}\" へ書き込めません。\n"
            f"原因: {exc}"
        ) from exc


def run(argv: list[str] | None = None) -> int:
    """CLIのエントリポイント。終了コードを返す。"""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        # 2. テンプレートを読み込む
        template = load_template(Path(args.template))

        # 4. 変数を抽出する（記法の検証も兼ねる）
        variables = extract_variables(template)

        # --show-variables: 変数一覧を表示して終了する
        if args.show_variables:
            print("テンプレート変数:")
            if variables:
                for name in variables:
                    print(f"- {name}")
            else:
                print("（変数はありません）")
            return 0

        # 3. TOMLデータを読み込む
        data = load_data(Path(args.data))

        # 5. 参照可能な形（ドット区切り）へ平坦化する
        lookup = flatten(data)

        # 6 & 9. 検証（未定義変数・未使用データ）
        check_unused = not args.no_unused_warning
        validation_warnings: list[str] = []
        if args.on_undefined == "error":
            # 未定義変数があればここで例外送出。未使用の警告も取得。
            validation_warnings = validate(variables, lookup, check_unused)
        elif check_unused:
            from .validator import find_unused

            for key in find_unused(variables, lookup):
                validation_warnings.append(
                    f"警告: TOML項目 \"{key}\" はテンプレートで使用されていません。"
                )

        # --check: 検証のみ。生成・出力は行わない。
        if args.check:
            for message in validation_warnings:
                _warn(message)
            print("検証に成功しました。")
            return 0

        # 7 & 8. 変換して置換する
        converter = Converter(
            array_separator=args.array_separator,
            strip_newlines=args.strip_newlines,
        )
        result, render_warnings = render(
            template, lookup, converter, on_undefined=args.on_undefined
        )

        # 警告を表示する（標準エラー出力）
        for message in validation_warnings + render_warnings:
            _warn(message)

        # 10. 出力する
        _write_output(result, args.output, args.force, _NEWLINES[args.newline])
        return 0

    except TemplateGeneratorError as exc:
        _warn(str(exc))
        return exc.exit_code

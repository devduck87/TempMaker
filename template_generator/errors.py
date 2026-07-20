"""独自例外の定義。

各例外は終了コード(exit_code)を持ち、CLIはこれを利用して
適切な終了コードでプロセスを終了する。

終了コード:
    0  正常終了
    1  一般エラー
    2  コマンドライン引数エラー
    3  入力ファイルエラー
    4  テンプレート検証エラー
    5  出力エラー
"""

from __future__ import annotations


class TemplateGeneratorError(Exception):
    """本ツールの基底例外。"""

    exit_code: int = 1


class InputFileError(TemplateGeneratorError):
    """入力ファイルの不存在・読み込み失敗・TOML構文エラーなど。"""

    exit_code = 3


class TemplateSyntaxError(TemplateGeneratorError):
    """テンプレートの変数記法が不正。"""

    exit_code = 4


class ValidationError(TemplateGeneratorError):
    """未定義変数など、テンプレート検証で検出されるエラー。"""

    exit_code = 4


class ConversionError(TemplateGeneratorError):
    """TOML値を文字列へ変換できない。"""

    exit_code = 4


class OutputError(TemplateGeneratorError):
    """出力ファイルへの書き込み失敗・上書きエラーなど。"""

    exit_code = 5

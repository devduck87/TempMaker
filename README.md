# 定型文生成ツール（TempMaker）

Markdownテンプレートへ、TOMLファイルの値を流し込み、定型文を生成するCLIツール。
文章の構造（Markdown）と入力データ（TOML）を分離することで、同じテンプレートを
複数のデータで再利用できる。

- Python 3.11 以降（`tomllib` を使用）
- 外部ライブラリ不要（標準ライブラリのみ）
- Windows / Linux / macOS 対応

## 使い方

```bash
# 標準出力へ生成
python main.py TEMPLATE DATA

# ファイルへ出力
python main.py TEMPLATE DATA -o output/report.md

# 検証のみ（生成しない）
python main.py TEMPLATE DATA --check

# テンプレート内の変数一覧を表示
python main.py TEMPLATE DATA --show-variables
```

例:

```bash
python main.py templates/work-report/template.md templates/work-report/sample.toml
```

## 変数記法

テンプレートには `{{ 変数名 }}` を記述する。前後の空白は無視される。

```markdown
担当者：{{ worker }}
判定：{{ test.result }}
```

- 変数名に使えるのは半角英数字・アンダースコア・ドット。先頭は英字またはアンダースコア。
- TOMLのテーブルはドット区切りで参照する（`{{ document.title }}`）。

## オプション

| オプション                 | 内容                |
| --------------------- | ----------------- |
| `-o FILE`             | 出力ファイルを指定する       |
| `--force`             | 出力ファイルを上書きする      |
| `--check`             | 生成せず、検証のみ行う       |
| `--no-unused-warning` | 未使用データの警告を無効化する   |
| `--show-variables`    | テンプレート内の変数一覧を表示する |
| `--array-separator SEP` | 配列を結合する区切り文字（既定: 改行） |
| `--strip-newlines`    | 文字列の先頭・末尾の改行を除去する |
| `--newline {lf,crlf,system}` | 出力の改行コード（既定: 実行環境の標準） |
| `--on-undefined {error,keep,empty,warning}` | 未定義変数の動作（既定: error） |
| `--version`           | バージョンを表示する        |
| `-h`, `--help`        | ヘルプを表示する          |

## 終了コード

| コード | 意味           |
| --- | ------------ |
| `0` | 正常終了         |
| `1` | 一般エラー        |
| `2` | コマンドライン引数エラー |
| `3` | 入力ファイルエラー    |
| `4` | テンプレート検証エラー  |
| `5` | 出力エラー        |

## プロジェクト構成

```text
TempMaker/
├─ main.py                    エントリポイント
├─ template_generator/        本体パッケージ
│  ├─ loader.py               Markdown・TOMLの読み込み
│  ├─ renderer.py             変数の抽出・置換
│  ├─ validator.py            未定義変数・未使用データの検証
│  ├─ converter.py            TOML値から文字列への変換
│  ├─ cli.py                  コマンドライン処理
│  └─ errors.py               独自例外
├─ templates/                 用途別テンプレート
├─ data/                      TOMLデータ
├─ output/                    生成結果の出力先
└─ tests/                     単体テスト
```

## テスト

```bash
python -m unittest discover -s tests
```

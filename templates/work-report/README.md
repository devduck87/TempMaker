# 作業報告テンプレート

## 用途

日常の作業報告を生成する。

## 必須変数

| 変数               | 内容    |
| ---------------- | ----- |
| `execution_date` | 実施日   |
| `worker`         | 担当者   |
| `target`         | 対象    |
| `description`    | 実施内容  |
| `result`         | 結果    |
| `note`           | 備考    |

## 入力例

`sample.toml` を参照。

## 実行例

```bash
python main.py templates/work-report/template.md templates/work-report/sample.toml
```

## 注意事項

- 備考が不要な場合も、`note` に「特になし」などの値を指定する。

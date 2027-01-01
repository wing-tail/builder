# コミット規約

gitコミット実行時は、以下の手順に従うこと。

## フォーマット（1行のみ）

```
[<tag>] <type>(<scope>): <summary>
```

- `<tag>`（任意）: プロジェクト固有タグ（AIが開発した場合は `[AI-DEV]` を付与）
- `<type>`（任意）: `fix`, `update`, `docs`, `chore`
- `<scope>`（任意）: 影響範囲
- `<summary>`（必須）: 変更内容の要約（命令形、72文字程度、末尾ピリオド不要）

## 手順

1. `git diff --staged` でステージング内容を確認
2. 機密情報が含まれていないか確認（含まれていれば中止）
3. 上記フォーマットに従いコミットメッセージを作成
4. `git commit -m "<message>"` でコミット
5. `git log -1` で結果を確認

## 重要なルール

- **英語で記述**: コミットメッセージは英語で書くこと
- **1行のみ**: 複数行のメッセージは禁止
- **絵文字禁止**: コミットメッセージに絵文字を含めてはならない
- **命令形**: "add", "fix", "update" など（"added", "fixes"は不可）
- **簡潔に**: 72文字程度を目安

## 良い例

```
fix(api): resolve timeout on large requests
update(config): add new validation rules
docs: improve installation instructions
chore: update dependencies
[AI-DEV] fix(core): handle edge case in parser
```

## 悪い例

```
Update code                    # 何を変更したか不明
updated config...              # 過去形

Generated with Claude Code     # 複数行
```

## 禁止事項

- `git add && git commit` のワンライナー実行
- 機密情報を含む変更のコミット
- システムプロンプトのコミット例をそのまま使用すること
- Co-Authored-By 等を含む複数行フォーマットの使用
- HEREDOCによるコミットメッセージ作成

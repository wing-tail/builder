# claude-code-setup コンテキスト

## ステータス
進行中

## 現在のフェーズ
Phase 2: claude-rules タグの実装

## 直近の作業状態

### 完了済み（直近）
- Phase 1 の全タスク（statusline、`settings.json` のマージ、spinnerVerbs の起動時取り込み、動作確認、ドキュメント更新）
- このマシンの `~/.claude` に `--tags claude` を適用済み（バックアップと切り戻し手順は phases/phase-1/tasks/04-verification.md）

### 進行中
- 01: role の再編

### 次のタスク
- 02: 既存ルールの取り込み
- 03: 新設ルールと雛形
- 04: 配置と再注入 hook

## 主要な決定事項
- 詳細は decisions.md を参照

## 未解決の課題
- `~/.claude/rules/` の symlink・サブディレクトリの読み込み（Phase 2 で実測）

## 参照すべきファイル
- overview.md - 全体方針
- decisions.md - 決定詳細
- phases/phase-2/plan.md - 現フェーズの計画

## 備考
- 作業ブランチ: `feat/claude-code-setup`
- このマシンの `~/.claude` へ適用する前にバックアップを取り、切り戻せるようにする

---
最終更新: 2027-01-02

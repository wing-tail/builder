# claude-code-setup コンテキスト

## ステータス
進行中

## 現在のフェーズ
Phase 1: claude タグの実装

## 直近の作業状態

### 完了済み（直近）
- Phase 1 の 01 statusline の修正と配置、02 `settings.json` のマージ処理、03 spinnerVerbs の起動時取り込み

### 進行中
- なし

### 次のタスク
- 04: 動作確認（このマシンの `~/.claude` への適用。事前にバックアップを取る）
- 05: ドキュメントの作成・更新

## 主要な決定事項
- 詳細は decisions.md を参照

## 未解決の課題
- core ルールの選定（Phase 2 着手時に決定）
- spinnerVerbs の反映タイミング（Phase 1 で実測）
- `~/.claude/rules/` の symlink・サブディレクトリの読み込み（Phase 2 で実測）

## 参照すべきファイル
- overview.md - 全体方針
- decisions.md - 決定詳細
- phases/phase-1/plan.md - 現フェーズの計画

## 備考
- 作業ブランチ: `feat/claude-code-setup`
- このマシンの `~/.claude` へ適用する前にバックアップを取り、切り戻せるようにする

---
最終更新: 2026-12-23

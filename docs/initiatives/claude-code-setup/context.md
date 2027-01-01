# claude-code-setup コンテキスト

## ステータス
進行中

## 現在のフェーズ
Phase 2: claude-rules タグの実装

## 直近の作業状態

### 完了済み（直近）
- Phase 2 の 01 role の再編、02 既存ルールの取り込み、03 新設ルールと雛形、04 配置と再注入 hook
- このマシンの `~/.claude` には `claude` タグだけを適用済み。`claude-rules` は未適用

### 進行中
- なし

### 次のタスク
- 05: builder 自身への適用（テスト基盤・コンテナ構成を導入するかの判断が必要）
- 06: 動作確認（このマシンへの適用と、compact・clear の操作が必要）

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

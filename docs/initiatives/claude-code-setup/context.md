# claude-code-setup コンテキスト

## ステータス
進行中

## 現在のフェーズ
Phase 2: claude-rules タグの実装

## 直近の作業状態

### 完了済み（直近）
- Phase 2 の 01 role の再編、02 既存ルールの取り込み、03 新設ルールと雛形、04 配置と再注入 hook

### 進行中
- 06: 動作確認。このマシンの `~/.claude` に `claude-rules` を適用済みで、検証用の hook も一時的に入っている。新しいセッションでの操作（起動、ファイルの読み込み、compact、clear）待ち。確認後は切り戻す（手順は phases/phase-2/tasks/06-verification.md）

### 次のタスク
- 05: builder 自身への適用（コンテナ構成は導入見送りで確定。テスト基盤の形は検討中）
- 07: ドキュメントの作成・更新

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

# claude-code-setup コンテキスト

## ステータス
進行中

## 現在のフェーズ
Phase 2: claude-rules タグの実装（完了。Phase 3 は計画の承認待ち）

## 直近の作業状態

### 完了済み（直近）
- Phase 2 の全タスク（role の再編、既存ルールの取り込み、新設ルールと雛形、配置と再注入 hook、builder 自身への適用、動作確認、ドキュメント更新）
- このマシンには `claude` タグの分だけが適用されている。`claude-rules` は動作確認の後に取り外した

### 進行中
- なし

### 次のタスク
- Phase 3（テスト基盤の導入、README の更新、通し検証）のフェーズ計画を作成し、承認を得る

## 主要な決定事項
- 詳細は decisions.md を参照

## 未解決の課題

## 参照すべきファイル
- overview.md - 全体方針
- decisions.md - 決定詳細
- phases/phase-2/plan.md - 現フェーズの計画

## 備考
- 作業ブランチ: `feat/claude-code-setup`
- このマシンの `~/.claude` へ適用する前にバックアップを取り、切り戻せるようにする

---
最終更新: 2027-01-02

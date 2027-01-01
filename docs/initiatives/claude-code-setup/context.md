# claude-code-setup コンテキスト

## ステータス
進行中

## 現在のフェーズ
Phase 2: claude-rules タグの実装

## 直近の作業状態

### 完了済み（直近）
- Phase 2 の 01〜04、06（role の再編、既存ルールの取り込み、新設ルールと雛形、配置と再注入 hook、動作確認）
- 動作確認のためにこのマシンへ適用した `claude-rules` は取り外し済み。`claude` タグの分だけが残っている

### 進行中
- 05: builder 自身への適用

### 次のタスク
- 07: ドキュメントの作成・更新
- Phase 3 のフェーズ計画（テスト基盤の導入、README の更新、通し検証）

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

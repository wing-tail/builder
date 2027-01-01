# builder 自身への適用

## 概要

- **目的**: builder を新しい雛形とルールに揃える
- **成功基準**: `docs/development.md` があり、`CLAUDE.md` が誘導している。ホストへの導入が目的である旨がプロジェクト側のルールにある
- **タイムボックス**: 30分
- **フォールバック**: なし

## 詳細計画

**着手日:** 2027-01-02

### サブタスク

1. [x] `docs/development.md` を雛形から作成する。コンテナ構成の導入見送りと、テスト基盤の方針を記録する
   - 成果物: `docs/development.md`
2. [x] ホストへの導入が目的である旨のプロジェクト側ルールを追加する
   - 成果物: `.claude/rules/host-provisioning.md`
3. [x] `CLAUDE.md` の誘導先と構成の記載を更新する
   - 成果物: `CLAUDE.md`
4. [x] `CLAUDE.md` を雛形と突き合わせる

## 作業ログ

### 2027-01-02
- タスク着手
- `docs/development.md` を雛形の構成で作成。開発環境、実行と検証（タグの明示、仮のホームディレクトリでの予行、前後比較、バックアップ、合格基準）、ブランチとコミット、プロジェクト固有の規約を記入した
- 「適用外とするルール」に2件を記録: コンテナベース開発の不適用、カバレッジ 100% の適用範囲（Python のコードのみ）と代わりの合格基準
- プロジェクト側のルール `.claude/rules/host-provisioning.md` を追加。ホストへの導入が目的であること、導入は playbook のタスクとして追加すること、playbook 実行時の注意（タグの明示、タグなしの全体実行は指示があるときだけ）を定めた
- `CLAUDE.md` の必須読み込みに `docs/development.md` を追加し、構成の記載に `.claude/rules/` と `docs/development.md` を加えた
- `CLAUDE.md` を雛形と突き合わせた。見出しの構成は雛形と一致。builder 固有の差分は、構成の記載と、必須読み込みに `README.md` を残している点

## 結果

- **状態:** 完了
- **成果物:** `docs/development.md`、`.claude/rules/host-provisioning.md`、`CLAUDE.md`
- **所要時間:** 20分
- **備考:** `docs/development.md` の「自動テストは未導入」の記述は、Phase 3 でテスト基盤を導入したときに更新する

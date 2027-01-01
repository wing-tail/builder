# 新設ルールと雛形

## 概要

- **目的**: グローバル化に必要なルールと雛形を作る
- **成功基準**: 既存プロジェクトへの適用、公開リポジトリでの開発の注意事項、プロジェクト文書の作成推奨の3ルールと、`CLAUDE.md`・`docs/development.md` の雛形がある
- **タイムボックス**: 45分
- **フォールバック**: なし

## 詳細計画

**着手日:** 2027-01-02

### サブタスク

1. [x] 既存プロジェクトへの適用ルールを作る（ボーイスカウトの原則、基盤が無いプロジェクトの扱い）
   - 成果物: `roles/claude/files/rules/existing-projects.md`
2. [x] 公開リポジトリでの開発の注意事項ルールを作る
   - 成果物: `roles/claude/files/rules/public-repository.md`
3. [x] プロジェクト文書の作成推奨ルールを作る
   - 成果物: `roles/claude/files/rules/project-documents.md`
4. [x] `CLAUDE.md` と `docs/development.md` の雛形を作る
   - 成果物: `roles/claude/files/rule-references/project-template/`
5. [x] 施策ルールの「入口の判断」から、プロジェクト文書の確認へ誘導する

### 設計メモ

- 雛形のファイル名は `CLAUDE.md` にしない。リポジトリ内に置いた `CLAUDE.md` は、その配下を読んだときに指示として読み込まれてしまうため

## 作業ログ

### 2027-01-02
- タスク着手
- 既存プロジェクトへの適用ルールを作成。問題に気づいたときの報告内容（何が問題か、修正コスト、修正の提案）と、基盤が無いプロジェクトでの手順（報告、導入コストの提示、見送り時の適用外と記録）を定めた
- 公開リポジトリでの開発ルールを作成。含めてはならないもの、コミット・push 前の確認、混入に気づいたときの手順を定めた。公開かどうか分からない場合は公開として扱う
- プロジェクト文書の整備ルールを作成。確認のタイミング、無い場合の扱い（施策管理なら必須、直接実行なら推奨）、作成手順を定めた
- 雛形2つを `rule-references/project-template/` に作成。`docs/development.md` の雛形には「適用外とするルール」の記録欄を設けた
- 施策ルールの「入口の判断」に、プロジェクト文書の確認への誘導を追加
- 常時読み込みは 18 件、約 14,700 文字になった

## 結果

- **状態:** 完了
- **成果物:** `roles/claude/files/rules/existing-projects.md`、`public-repository.md`、`project-documents.md`、`roles/claude/files/rule-references/project-template/`
- **所要時間:** 30分
- **備考:** なし

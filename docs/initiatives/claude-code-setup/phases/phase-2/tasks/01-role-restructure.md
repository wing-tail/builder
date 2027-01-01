# role の再編

## 概要

- **目的**: `settings.json` のマージ処理を両タグで共用できる構成にする
- **成功基準**: タスクが `claude` 用と `claude-rules` 用に分かれ、`--tags claude` の結果が再編前と一致する
- **タイムボックス**: 20分
- **フォールバック**: 共用が難しい場合は、マージ処理を各タスクファイルに持たせる

## 詳細計画

**着手日:** 2027-01-02

### サブタスク

1. [x] マージ処理を、管理キーを引数に取る共用のタスクファイルに切り出す
   - 成果物: `roles/claude/tasks/merge-settings.yml`
2. [x] 既存のタスクを `claude` 用のタスクファイルに移し、`main.yml` でタグを付けて読み込む
   - 成果物: `roles/claude/tasks/main.yml`、`roles/claude/tasks/settings.yml`
3. [x] `workstation.yml` の role 指定からタグを外す（タグはタスク側で付ける）
4. [x] 再編の前後で `--list-tasks` と、仮のホームディレクトリでの実行結果を比較する
   - 成果物: 比較結果

## 作業ログ

### 2027-01-02
- タスク着手
- マージ処理を `merge-settings.yml` に切り出し、管理キーを変数 `claude_settings_fragment` で受け取る形にした
- 既存のタスクを `settings.yml` に移し、`main.yml` で `claude` タグを付けて読み込む。`workstation.yml` の role 指定からタグを外した
- 確認
  - `--tags claude` の `--list-tasks` が再編前と一致
  - `--tags vim` には `claude` role のタスクが含まれない。タグなしでは全タスクが含まれる
  - 仮のホームディレクトリ（既存の設定を複製）: 1回目は symlink 3件、2回目は変更なし。`settings.json` は書き換えなし
  - 仮のホームディレクトリ（空）: 管理キーだけの `settings.json` が新規作成される
  - 実際の `~/.claude` は前後で一致（`settings.json` のハッシュ、symlink、ルール・hook のファイル構成）

## 結果

- **状態:** 完了
- **成果物:** `roles/claude/tasks/main.yml`、`settings.yml`、`merge-settings.yml`、`workstation.yml`
- **所要時間:** 15分
- **備考:** `claude-rules` 用のタスクファイルはタスク 04 で追加する

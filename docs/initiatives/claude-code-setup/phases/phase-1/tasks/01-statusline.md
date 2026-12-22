# statusline の修正と配置

## 概要

- **目的**: 両 OS で同じ表示になる statusline をリポジトリで管理する
- **成功基準**: `roles/claude/files/statusline.sh` が macOS と Ubuntu コンテナで全項目を表示する
- **タイムボックス**: 30分
- **フォールバック**: jq での時刻整形が使えない場合は `date` の方言分岐に戻す

## 詳細計画

**着手日:** 2026-12-23

### サブタスク

1. [ ] 現行の statusline を `roles/claude/files/statusline.sh` に取り込む
   - 成果物: `roles/claude/files/statusline.sh`
2. [ ] 時刻の整形を jq の `strflocaltime` に置き換える
3. [ ] タイムゾーン指定を `JST-9` にする
4. [ ] カンマ区切りをロケール非依存の実装にする
5. [ ] macOS と Ubuntu コンテナで同じ入力を与え、出力を比較する
   - 成果物: 比較結果
6. [ ] `claude` role を追加し、`statusline.sh` を symlink で配置するタスクを書く
   - 成果物: `roles/claude/tasks/main.yml`、`roles/claude/defaults/main.yml`、`workstation.yml`

### 実行順序・依存関係

1 → 2〜4 → 5 → 6

## 作業ログ

### 2026-12-23
- タスク着手

## 結果

（タスク完了時に記載）

# statusline の修正と配置

## 概要

- **目的**: 両 OS で同じ表示になる statusline をリポジトリで管理する
- **成功基準**: `roles/claude/files/statusline.sh` が macOS と Ubuntu コンテナで全項目を表示する
- **タイムボックス**: 30分
- **フォールバック**: jq での時刻整形が使えない場合は `date` の方言分岐に戻す

## 詳細計画

**着手日:** 2026-12-23

### サブタスク

1. [x] 現行の statusline を `roles/claude/files/statusline.sh` に取り込む
   - 成果物: `roles/claude/files/statusline.sh`
2. [x] 時刻の整形を jq の `strflocaltime` に置き換える
3. [x] タイムゾーン指定を `JST-9` にする
4. [x] カンマ区切りをロケール非依存の実装にする
5. [x] macOS と Ubuntu コンテナで同じ入力を与え、出力を比較する
   - 成果物: 比較結果
6. [x] `claude` role を追加し、`statusline.sh` を symlink で配置するタスクを書く
   - 成果物: `roles/claude/tasks/main.yml`、`roles/claude/defaults/main.yml`、`workstation.yml`

### 実行順序・依存関係

1 → 2〜4 → 5 → 6

## 作業ログ

### 2026-12-23
- タスク着手
- 現行の statusline を取り込み、3点を修正
- macOS: 同じ入力で修正前後の出力が一致（リセット時刻が整数のとき）。リセット時刻が小数の入力では、修正前は時刻が欠け、修正後は表示される
- Ubuntu 24.04 コンテナ（tzdata なし、ロケール未設定、jq 1.7）: 日本時間、リセット時刻、カンマ区切りが macOS と同じ表示になることを確認
- 発見: レートリミット情報が無い入力では、スクリプトの終了コードが 1 になっていた（修正前から）。末尾に `exit 0` を追加
- `claude` role を追加。配置先は変数 `claude_config_dir`（既定は `~/.claude`）
- 検証用ディレクトリに対して `--tags claude` を実行。1回目は実ファイルが symlink に置き換わり、2回目以降は変更なし

## 結果

- **状態:** 完了
- **成果物:** `roles/claude/files/statusline.sh`、`roles/claude/tasks/main.yml`、`roles/claude/defaults/main.yml`、`workstation.yml`
- **所要時間:** 25分
- **備考:** このマシンの `~/.claude` への適用はタスク 04 で行う

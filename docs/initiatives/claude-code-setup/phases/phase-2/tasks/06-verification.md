# 動作確認

## 概要

- **目的**: 完了条件を実測する
- **成功基準**: このマシンに適用して起動時・条件付き・compact 後・clear 後の読み込みを確認し、切り戻す
- **タイムボックス**: 45分
- **フォールバック**: 問題が出たらバックアップから切り戻す

## 詳細計画

**着手日:** 2027-01-02

### サブタスク

1. [x] 変更対象のファイルをリポジトリ外へバックアップする
2. [x] このマシンに `--tags claude-rules` を適用し、実行前後の差分を確認する
3. [x] 読み込みを記録する検証用の hook を一時的に追加する
4. [ ] 検証用ディレクトリで新しいセッションを起動し、以下を確認する（利用者の操作が必要）
   - 起動時に常時ルールが読み込まれる
   - 対象の拡張子のファイルを読むと、言語別ルールが読み込まれる
   - compact 後にルールが再読込される
   - clear 後にルールが再読込される
5. [ ] 検証用の hook を外し、このマシンから `claude-rules` の配置を外す
6. [ ] 切り戻し手順を記録する

## 切り戻し手順

バックアップは `~/.claude.builder-backup/20270102-phase2/`（適用前の `settings.json`、symlink とルール・hook の一覧）。

```sh
rm ~/.claude/rules/common ~/.claude/rule-references ~/.claude/hooks/reload-rules.sh
jq 'del(.hooks.InstructionsLoaded)
    | .hooks.SessionStart |= map(select(((.hooks // []) | any(.command | test("reload-rules"))) | not))' \
  ~/.claude/settings.json > ~/.claude/settings.json.tmp && mv ~/.claude/settings.json.tmp ~/.claude/settings.json
```

- 1行目で消すのは symlink 3件だけで、リポジトリ内の実体は残る
- 2行目は、再注入 hook と検証用の hook だけを `settings.json` から取り除く。他の設定は変えない
- 適用前の `settings.json` を丸ごと戻す方法もあるが、適用後に Claude Code や他のツールが書き込んだ変更も失われる

## 作業ログ

### 2027-01-02
- タスク着手（タスク 05 は判断待ちの項目があるため、先に着手した）
- 適用前の `settings.json` と、symlink・ルール・hook の一覧をバックアップ
- このマシンに `--tags claude-rules` を適用
  - 1回目: symlink 3件（ルール、参照ドキュメント、再注入スクリプト）と、再注入 hook 1件の追加
  - 2回目: 変更なし
  - `settings.json` の差分は hook 1件の追加だけ。他のキー、キー順、権限は適用前と一致
  - 既存のユーザールール（`~/.claude/rules/` 直下）はそのまま
- 配置先のパス経由で再注入スクリプトを実行: 指示と18件の一覧を出力（約 1,200 文字）
- 読み込みを記録する検証用の hook（`InstructionsLoaded`）を `settings.json` に一時的に追加。記録先はバックアップと同じディレクトリ
- 検証用の hook を追加した状態でも、両タグの再実行は変更なし
- 検証用ディレクトリ `~/claude-rules-check/`（Python と Go の小さなファイルだけ）を作成
- 新しいセッションでの確認（検証用の hook の記録と、セッションの記録を照合）
  - 起動時: 新しい常時ルール 18 件すべてが読み込まれた。サブディレクトリ配下を含め、symlink 越しに読まれている。既存のユーザールール 2 件も読み込まれた
  - 言語別ルール: Python のファイルを読んだ時点で、Python の規約 2 件が読み込まれた
  - compact 後の標準の再読込: compact の直後に、常時ルール 20 件すべてが compact を理由に読み直された。公式ドキュメントに記載の無い組み合わせ（ユーザー側、サブディレクトリ、リポジトリを指す symlink）でも、標準の再読込が働く
  - 再注入 hook: compact の直後に発火し、再読込の指示と一覧がコンテキストに入った
  - 指示への追従: compact 後の最初の発言で、共通ルール 18 件をすべて読み直した。プロジェクトの `CLAUDE.md` も読もうとし、存在しないことを確認した。そのうえで、ファイル操作の前に施策管理とプロジェクト文書の確認を行う旨を自分から述べた
- 未確認: clear 後の再読込

## 結果

（タスク完了時に記載）

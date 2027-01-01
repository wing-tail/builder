#!/bin/bash
# SessionStart hook の標準出力はコンテキストに入るが、文字数に上限がある。
# 上限に左右されないよう、ルールの本文ではなく再読み込みの指示と位置だけを出力する。

CONFIG_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
RULES_DIR="$CONFIG_DIR/rules/common"
REFERENCES_DIR="$CONFIG_DIR/rule-references"

[ -d "$RULES_DIR" ] || exit 0

# 本文の区切り線や本文中の記述を誤認しないよう、先頭の frontmatter だけを見る
is_conditional() {
    awk 'NR == 1 { if ($0 != "---") exit; next }
         $0 == "---" { exit }
         /^paths:/ { found = 1; exit }
         END { exit !found }' "$1" 2>/dev/null
}

display_path() {
    local tilde='~'
    echo "${1/#$HOME/$tilde}"
}

echo "=== ルールの再読み込み（必須） ==="
echo ""
echo "コンテキストが圧縮またはクリアされた。"
echo "作業を再開する前に、以下のファイルをすべて Read ツールで読み込むこと。"
echo "「覚えているから読み込み不要」という判断は禁止する。"
echo "読み込みが完了するまで、ファイル操作を伴う作業を再開してはならない。"
echo ""
echo "--- 共通ルール ---"
find -L "$RULES_DIR" -name '*.md' -type f | sort | while read -r rule_file; do
    is_conditional "$rule_file" || echo "- $(display_path "$rule_file")"
done
echo ""
echo "--- プロジェクト ---"
echo "- プロジェクトのルートにある CLAUDE.md（存在する場合）"
echo "- CLAUDE.md の「進行中施策」に施策がある場合:"
echo "  - $(display_path "$REFERENCES_DIR/initiative-guide.md")"
echo "  - $(display_path "$REFERENCES_DIR/initiative-workflow.md")"
echo "  - 施策ディレクトリの context.md、overview.md、decisions.md"

exit 0

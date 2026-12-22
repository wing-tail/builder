#!/bin/bash
# 台詞ディレクトリの *.txt（1行1台詞）を settings.json の spinnerVerbs に取り込む。
# SessionStart hook の標準出力はコンテキストに入るため、何も出力しない。
# 前提が欠ける場合も起動を妨げないよう、常に正常終了する。

CONFIG_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
VERBS_DIR="$CONFIG_DIR/spinner-verbs"
SETTINGS="$CONFIG_DIR/settings.json"

command -v jq >/dev/null 2>&1 || exit 0
[ -d "$VERBS_DIR" ] && [ -f "$SETTINGS" ] || exit 0

shopt -s nullglob
FILES=("$VERBS_DIR"/*.txt)
[ ${#FILES[@]} -gt 0 ] || exit 0

TMP=$(mktemp "$SETTINGS.XXXXXX" 2>/dev/null) || exit 0
trap 'rm -f "$TMP"' EXIT
cp -p "$SETTINGS" "$TMP" 2>/dev/null || exit 0

# 内容が同じ、または台詞が0件なら何も出力しない（= 書き換えない）
if cat "${FILES[@]}" | jq -Rn --slurpfile settings "$SETTINGS" '
    [inputs | sub("\r$"; "") | select(test("\\S"))] as $verbs
    | $settings[0]
    | if ($verbs | length) == 0 or .spinnerVerbs.verbs == $verbs then empty
      else .spinnerVerbs = ((.spinnerVerbs // {mode: "replace"}) + {verbs: $verbs})
      end' > "$TMP" 2>/dev/null && [ -s "$TMP" ]; then
    mv "$TMP" "$SETTINGS" 2>/dev/null
fi

exit 0

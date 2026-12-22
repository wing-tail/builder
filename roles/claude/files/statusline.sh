#!/bin/bash
input=$(cat)

# 3桁カンマ区切り関数
format_number() {
    local n=$1 out=""
    while [ ${#n} -gt 3 ]; do
        out=",${n: -3}${out}"
        n=${n%???}
    done
    echo "${n}${out}"
}

# 表示用タイムゾーン（POSIX形式。タイムゾーンデータベースに依存しない）
DISPLAY_TZ="JST-9"

# エポック秒を表示用の日時に整形（jqで整形し、dateの方言差を避ける）
format_epoch() {
    echo "$input" | TZ="$DISPLAY_TZ" jq -r "$1 // empty | floor | strflocaltime(\"%Y-%m-%d %H:%M:%S\")" 2>/dev/null
}

# 色設定
GREEN='\033[32m'
YELLOW='\033[33m'
RED='\033[31m'
BRIGHT_WHITE='\033[97m'
BRIGHT_CYAN='\033[96m'
BRIGHT_MAGENTA='\033[95m'
SKY_BLUE='\033[38;5;81m'
ORANGE='\033[38;5;208m'
LIME='\033[38;5;119m'
RESET='\033[0m'

# セパレータ
SEP="${BRIGHT_WHITE} | ${RESET}"

# 色選択（パーセンテージに応じて）
color_by_percent() {
    local pct=$1
    if [ "$pct" -lt 50 ]; then echo "$GREEN"
    elif [ "$pct" -lt 70 ]; then echo "$YELLOW"
    else echo "$RED"
    fi
}

# ゲージ生成（幅指定可）
make_gauge() {
    local pct=$1 width=${2:-10}
    local filled=$((pct * width / 100))
    local empty=$((width - filled))
    local gauge=""
    for ((i=0; i<filled; i++)); do gauge+="█"; done
    for ((i=0; i<empty; i++)); do gauge+="░"; done
    echo "$gauge"
}

# --- 1行目: 日時 | モデル | (ブランチ/WT |) ディレクトリ | コンテキスト ---

# 現在日時
DATETIME=$(TZ="$DISPLAY_TZ" date +"%Y-%m-%d %H:%M:%S")

# モデル表示名
MODEL=$(echo "$input" | jq -r '.model.display_name')

# ディレクトリ
CURRENT_DIR=$(echo "$input" | jq -r '.workspace.current_dir')
DIR_NAME=$(basename "$CURRENT_DIR")

# Gitブランチ
BRANCH=""
if git -C "$CURRENT_DIR" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    BRANCH=$(git -C "$CURRENT_DIR" symbolic-ref --short HEAD 2>/dev/null || git -C "$CURRENT_DIR" rev-parse --short HEAD 2>/dev/null)
fi

# ワークツリー
WORKTREE_INFO=""
WT_NAME=$(echo "$input" | jq -r '.worktree.name // empty')
if [ -n "$WT_NAME" ]; then
    WT_BRANCH=$(echo "$input" | jq -r '.worktree.branch // empty')
    WT_ORIG_BRANCH=$(echo "$input" | jq -r '.worktree.original_branch // empty')
    WORKTREE_INFO="wt:${WT_NAME}"
    if [ -n "$WT_BRANCH" ]; then
        WORKTREE_INFO+="(${WT_BRANCH}"
        [ -n "$WT_ORIG_BRANCH" ] && WORKTREE_INFO+="←${WT_ORIG_BRANCH}"
        WORKTREE_INFO+=")"
    fi
fi

# コンテキストウィンドウ
CONTEXT_SIZE=$(echo "$input" | jq -r '.context_window.context_window_size // 0')
PERCENT=$(echo "$input" | jq -r '.context_window.used_percentage // 0')
PERCENT=${PERCENT%.*}
: "${PERCENT:=0}"

# used_percentage から現在使用トークン数を逆算
CURRENT_TOKENS=$((CONTEXT_SIZE * PERCENT / 100))

CTX_GAUGE=$(make_gauge "$PERCENT" 10)
CTX_COLOR=$(color_by_percent "$PERCENT")
CURRENT_FMT=$(format_number "$CURRENT_TOKENS")
SIZE_FMT=$(format_number "$CONTEXT_SIZE")
CONTEXT_INFO="${CTX_COLOR}[${CTX_GAUGE}] ${PERCENT}%${RESET} ${BRIGHT_CYAN}(${CURRENT_FMT} / ${SIZE_FMT})${RESET}"

# 1行目組み立て
LINE1="${SKY_BLUE}${DATETIME}${RESET}${SEP}${BRIGHT_MAGENTA}${MODEL}${RESET}"

if [ -n "$WORKTREE_INFO" ]; then
    LINE1+="${SEP}${ORANGE}${WORKTREE_INFO}${RESET}"
elif [ -n "$BRANCH" ]; then
    LINE1+="${SEP}${ORANGE}${BRANCH}${RESET}"
fi

LINE1+="${SEP}${LIME}${DIR_NAME}${RESET}${SEP}${CONTEXT_INFO}"

# --- 2行目: レートリミット（5h | 7d） ---

LINE2=""

# 5時間枠
RL_5H=$(echo "$input" | jq -r '.rate_limits.five_hour.used_percentage // empty')
if [ -n "$RL_5H" ]; then
    RL_5H_INT=${RL_5H%.*}
    : "${RL_5H_INT:=0}"
    RL_5H_GAUGE=$(make_gauge "$RL_5H_INT" 10)
    RL_5H_COLOR=$(color_by_percent "$RL_5H_INT")
    RL_5H_TIME=$(format_epoch '.rate_limits.five_hour.resets_at')
    LINE2+="${BRIGHT_MAGENTA}5h limit${RESET} ${RL_5H_COLOR}[${RL_5H_GAUGE}] ${RL_5H_INT}%${RESET}"
    [ -n "$RL_5H_TIME" ] && LINE2+=" ${BRIGHT_CYAN}/ ${RL_5H_TIME}${RESET}"
fi

# 7日間枠
RL_7D=$(echo "$input" | jq -r '.rate_limits.seven_day.used_percentage // empty')
if [ -n "$RL_7D" ]; then
    RL_7D_INT=${RL_7D%.*}
    : "${RL_7D_INT:=0}"
    RL_7D_GAUGE=$(make_gauge "$RL_7D_INT" 10)
    RL_7D_COLOR=$(color_by_percent "$RL_7D_INT")
    RL_7D_TIME=$(format_epoch '.rate_limits.seven_day.resets_at')
    [ -n "$LINE2" ] && LINE2+="${SEP}"
    LINE2+="${BRIGHT_MAGENTA}7d limit${RESET} ${RL_7D_COLOR}[${RL_7D_GAUGE}] ${RL_7D_INT}%${RESET}"
    [ -n "$RL_7D_TIME" ] && LINE2+=" ${BRIGHT_CYAN}/ ${RL_7D_TIME}${RESET}"
fi

# --- 出力 ---
echo -e "$LINE1"
[ -n "$LINE2" ] && echo -e "$LINE2"

exit 0

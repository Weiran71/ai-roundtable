#!/bin/bash
# AI Roundtable - Quick Answer Mode
# Usage: quick-answer.sh "question"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIB_DIR="$SCRIPT_DIR/lib"
VENV_DIR="$HOME/.openclaw/workspace/camoufox-env"

if [ -z "$1" ]; then
    echo "Usage: $0 \"question\""
    exit 1
fi

QUESTION="$1"
TIMESTAMP=$(date +%s)
TMP_DIR="/tmp/ai-roundtable-$TIMESTAMP"
mkdir -p "$TMP_DIR"

echo "AI 圆桌讨论 - 快速模式"
echo "问题：$QUESTION"
echo ""

source "$VENV_DIR/bin/activate"

# GPT first
echo "调用 GPT..."
python3 "$LIB_DIR/gpt.py" "$QUESTION" --screenshot "$TMP_DIR/gpt_screenshot.png" > "$TMP_DIR/gpt.txt" 2>&1
echo "GPT 完成"

# Then Doubao
echo "调用豆包..."
python3 "$LIB_DIR/doubao.py" "$QUESTION" --screenshot "$TMP_DIR/doubao_screenshot.png" > "$TMP_DIR/doubao.txt" 2>&1
echo "豆包完成"

# Generate report
python3 "$LIB_DIR/generate_quick_report.py" \
    --question "$QUESTION" \
    --tmp-dir "$TMP_DIR"

echo ""
echo "正在发送截图到飞书..."
python3 "$LIB_DIR/send_screenshots.py" \
    --tmp-dir "$TMP_DIR" \
    --topic "$QUESTION"

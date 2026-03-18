#!/bin/bash
# AI Roundtable - Deep Discussion Mode (3 rounds)
# Usage: deep-discuss.sh "topic"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIB_DIR="$SCRIPT_DIR/lib"
VENV_DIR="$HOME/.openclaw/workspace/camoufox-env"

if [ -z "$1" ]; then
    echo "Usage: $0 \"topic\""
    exit 1
fi

TOPIC="$1"
TIMESTAMP=$(date +%s)
TMP_DIR="/tmp/ai-roundtable-$TIMESTAMP"
mkdir -p "$TMP_DIR"

echo "AI 圆桌讨论 - 深度模式（3轮）"
echo "话题：$TOPIC"
echo ""

source "$VENV_DIR/bin/activate"

Q1="$TOPIC"
Q2="基于你刚才的观点，你认为最关键的挑战是什么？为什么？"
Q3="综合前面的讨论，你认为最可能的解决方案是什么？"

# Write rounds to file
printf "%s\n%s\n%s\n" "$Q1" "$Q2" "$Q3" > "$TMP_DIR/rounds.txt"

echo "正在并行调度 GPT 和豆包（3轮持久会话）..."

python3 "$LIB_DIR/gpt.py" --rounds-file "$TMP_DIR/rounds.txt" --output-dir "$TMP_DIR" > "$TMP_DIR/gpt_log.txt" 2>&1 &
GPT_PID=$!

python3 "$LIB_DIR/doubao.py" --rounds-file "$TMP_DIR/rounds.txt" --output-dir "$TMP_DIR" > "$TMP_DIR/doubao_log.txt" 2>&1 &
DOUBAO_PID=$!

wait $GPT_PID
wait $DOUBAO_PID

echo "讨论完成，生成报告..."

python3 "$LIB_DIR/generate_report.py" \
    --topic "$TOPIC" \
    --tmp-dir "$TMP_DIR" \
    --q2 "$Q2" \
    --q3 "$Q3"

echo ""
echo "正在发送截图到飞书..."

python3 "$LIB_DIR/send_screenshots.py" \
    --tmp-dir "$TMP_DIR" \
    --topic "$TOPIC"

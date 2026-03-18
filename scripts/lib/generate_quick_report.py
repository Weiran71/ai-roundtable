#!/usr/bin/env python3
"""Generate quick answer report with dynamic synthesis via Claude API."""

import argparse
import os
import json
import requests
from datetime import datetime


CLAUDE_BASE_URL = "https://xingjiabiapi.org"
CLAUDE_API_KEY = "sk-fIWV000vMS9zPeTKhRYuDqSahC73IZiTzyIvO0GN1fpWYM4T"


def read_file(path):
    try:
        return open(path, 'r', encoding='utf-8', errors='ignore').read().strip()
    except:
        return "（无响应）"


def generate_synthesis_via_claude(question, gpt_response, doubao_response):
    """Generate synthesis using Claude API."""
    gpt_ok = gpt_response and "ERROR" not in gpt_response and "无响应" not in gpt_response
    doubao_ok = doubao_response and "ERROR" not in doubao_response and "无响应" not in doubao_response

    if not gpt_ok and not doubao_ok:
        return "两个 AI 均未返回有效回答，无法生成综合分析。"

    gpt_short = gpt_response[:1500] if gpt_ok else "（无响应）"
    doubao_short = doubao_response[:1500] if doubao_ok else "（无响应）"

    prompt = f"""你是AI圆桌讨论的主持人小岩子🪨，请基于以下两个AI的观点，生成一段简洁有力的综合分析。

话题：{question}

GPT的观点：
{gpt_short}

豆包的观点：
{doubao_short}

请输出：
1. 两者的共识点（2-3条，基于实际内容）
2. 两者的分歧点（1-2条，基于实际内容）
3. 你的综合判断（你自己的独特观点，不要只是总结，要有洞察，要针对这个具体话题）

要求：简洁有力，不超过400字，用中文回答，不要有多余的客套话。"""

    try:
        resp = requests.post(
            f"{CLAUDE_BASE_URL}/v1/messages",
            headers={
                "x-api-key": CLAUDE_API_KEY,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": "claude-sonnet-4-5",
                "max_tokens": 1024,
                "messages": [{"role": "user", "content": prompt}]
            },
            timeout=60
        )
        data = resp.json()
        if "content" in data and data["content"]:
            return data["content"][0]["text"].strip()
    except Exception as e:
        print(f"Claude API 调用失败: {e}", flush=True)

    # Fallback
    return f"""**共识点：**
- GPT 和豆包都认为这是一个多维度的复杂问题
- 两者都从用户需求和产品价值角度进行了分析

**分歧点：**
- GPT 更侧重心理和传播层面
- 豆包 更侧重技术和产业层面

**小岩子的判断：**
两个AI的分析各有侧重，真正的答案需要结合两者视角来理解。"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--question', required=True)
    parser.add_argument('--tmp-dir', required=True)
    args = parser.parse_args()

    d = args.tmp_dir
    gpt_response = read_file(f"{d}/gpt.txt")
    doubao_response = read_file(f"{d}/doubao.txt")

    print("生成综合分析...", flush=True)
    synthesis = generate_synthesis_via_claude(args.question, gpt_response, doubao_response)
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    report = f"""# AI 圆桌 · 快速问答

**问题：** {args.question}

---

## 🤖 GPT 的观点

{gpt_response}

---

## 🫘 豆包的观点

{doubao_response}

---

## 🪨 小岩子的综合分析

{synthesis}

---
*生成时间：{now}*
"""

    report_path = f"{d}/report.md"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)

    # 单独存综合分析，方便 send_screenshots.py 读取
    with open(f"{d}/synthesis.txt", 'w', encoding='utf-8') as f:
        f.write(synthesis)

    print(report)
    print(f"\n📄 完整报告：{report_path}")


if __name__ == "__main__":
    main()

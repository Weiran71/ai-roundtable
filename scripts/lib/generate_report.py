#!/usr/bin/env python3
"""Generate roundtable discussion report."""

import argparse
import os
from datetime import datetime


def read_file(path):
    try:
        return open(path, 'r', encoding='utf-8', errors='ignore').read().strip()
    except:
        return "（无响应）"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--topic', required=True)
    parser.add_argument('--tmp-dir', required=True)
    parser.add_argument('--q2', default="基于第1轮的观点，你认为最关键的挑战是什么？")
    parser.add_argument('--q3', default="综合前面的讨论，你认为最可能的解决方案是什么？")
    args = parser.parse_args()

    d = args.tmp_dir
    gpt_r1 = read_file(f"{d}/gpt_round1.txt")
    doubao_r1 = read_file(f"{d}/doubao_round1.txt")
    gpt_r2 = read_file(f"{d}/gpt_round2.txt")
    doubao_r2 = read_file(f"{d}/doubao_round2.txt")
    gpt_r3 = read_file(f"{d}/gpt_round3.txt")
    doubao_r3 = read_file(f"{d}/doubao_round3.txt")

    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    report = f"""# AI 圆桌 · 深度讨论

**话题：** {args.topic}

---

## 第1轮：初步观点

### 🤖 GPT
{gpt_r1}

### 🫘 豆包
{doubao_r1}

---

## 第2轮：深入追问
**追问：** {args.q2}

### 🤖 GPT
{gpt_r2}

### 🫘 豆包
{doubao_r2}

---

## 第3轮：最终讨论
**追问：** {args.q3}

### 🤖 GPT
{gpt_r3}

### 🫘 豆包
{doubao_r3}

---
*生成时间：{now}*
"""

    report_path = f"{d}/report.md"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)

    print(report)
    print(f"\n📄 完整报告：{report_path}")


if __name__ == "__main__":
    main()

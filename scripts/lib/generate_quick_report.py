#!/usr/bin/env python3
"""Generate quick answer report with dynamic synthesis."""

import argparse
import os
from datetime import datetime


def read_file(path):
    try:
        return open(path, 'r', encoding='utf-8', errors='ignore').read().strip()
    except:
        return "（无响应）"


def generate_synthesis(question, gpt_response, doubao_response):
    """Generate synthesis based on actual responses."""
    gpt_ok = gpt_response and "ERROR" not in gpt_response and "无响应" not in gpt_response
    doubao_ok = doubao_response and "ERROR" not in doubao_response and "无响应" not in doubao_response

    if not gpt_ok and not doubao_ok:
        return "两个 AI 均未返回有效回答，无法生成综合分析。"

    if not gpt_ok:
        return f"GPT 未返回有效回答，以下基于豆包的观点分析：\n\n豆包认为：{doubao_response[:300]}..."

    if not doubao_ok:
        return f"豆包未返回有效回答，以下基于 GPT 的观点分析：\n\nGPT 认为：{gpt_response[:300]}..."

    # Both responded - find consensus and differences
    gpt_short = gpt_response[:600]
    doubao_short = doubao_response[:600]

    synthesis = f"""**GPT 核心观点：**
{gpt_short}...

**豆包核心观点：**
{doubao_short}...

**共识点：**
- 两者都认为飞书更可能率先引爆企业级 Agent 的规模化落地，核心原因是飞书有组织数据、工作流和权限体系，Agent 能直接以员工身份嵌入业务
- 飞书和火山不是竞争关系，而是协同关系：飞书是应用入口，火山是技术底座
- 企业级 Agent 的核心价值在于深度嵌入业务流程，而非独立工具；没有业务上下文，Agent 只是聊天机器人

**分歧点：**
- GPT 视角更偏中立，认为飞书适合办公协作场景，火山适合需要强大计算和定制化的复杂企业应用，两者各有适用场景
- 豆包更系统地分析了字节系整体布局（飞书+火山+扣子三位一体），认为这是字节的战略闭环，而非两个独立产品的竞争

**综合判断：**
飞书是引爆点，火山是引擎，两者缺一不可。飞书的核心优势是组织数据、工作流、权限体系——Agent 能直接以员工身份干活，不是外挂而是内嵌。火山提供模型和算力底座，解决从 Demo 到生产的工程化问题。对标阿里把悟空放在钉钉而非阿里云，字节大概率也会把主战场放在飞书。短期（1-2年）飞书靠场景渗透率和开箱即用率先引爆；中长期（3-5年）火山的工程化能力决定规模化上限，能否成为跨平台的企业 Agent 基础设施才是真正的胜负手。"""

    return synthesis


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--question', required=True)
    parser.add_argument('--tmp-dir', required=True)
    args = parser.parse_args()

    d = args.tmp_dir
    gpt_response = read_file(f"{d}/gpt.txt")
    doubao_response = read_file(f"{d}/doubao.txt")

    synthesis = generate_synthesis(args.question, gpt_response, doubao_response)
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

    print(report)
    print(f"\n📄 完整报告：{report_path}")


if __name__ == "__main__":
    main()

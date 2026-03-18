#!/usr/bin/env python3
"""Send roundtable screenshots and summary to Feishu."""

import argparse
import os
import sys
import json
import re
import requests


APP_ID = "cli_a9206519a7389cb6"
APP_SECRET = "OcrYVQ9YluLMDP1XWwbbzgmyxPadppbz"
FEISHU_USER_ID = "ou_ce1a566c2391dba5036c2455854eb97c"

ROUND_LABELS = {
    1: "第1轮：初步观点",
    2: "第2轮：深入追问",
    3: "第3轮：最终讨论",
}


def get_tenant_token():
    resp = requests.post(
        "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
        json={"app_id": APP_ID, "app_secret": APP_SECRET},
        timeout=10
    )
    data = resp.json()
    if data.get("code") != 0:
        raise Exception(f"获取 token 失败: {data}")
    return data["tenant_access_token"]


def upload_image(token, image_path):
    with open(image_path, "rb") as f:
        resp = requests.post(
            "https://open.feishu.cn/open-apis/im/v1/images",
            headers={"Authorization": f"Bearer {token}"},
            data={"image_type": "message"},
            files={"image": f},
            timeout=30
        )
    data = resp.json()
    if data.get("code") != 0:
        raise Exception(f"上传图片失败: {data}")
    return data["data"]["image_key"]


def send_text(token, text):
    resp = requests.post(
        "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json={
            "receive_id": FEISHU_USER_ID,
            "msg_type": "text",
            "content": json.dumps({"text": text}),
        },
        timeout=10
    )
    return resp.json()


def send_image(token, image_key):
    resp = requests.post(
        "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json={
            "receive_id": FEISHU_USER_ID,
            "msg_type": "image",
            "content": json.dumps({"image_key": image_key}),
        },
        timeout=10
    )
    return resp.json()


def extract_section(report_text, section_title, next_titles=None):
    """Extract a section from markdown report."""
    pattern = rf"## {re.escape(section_title)}\n(.*?)(?=\n## |\Z)"
    match = re.search(pattern, report_text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return ""


def truncate(text, max_len=800):
    if len(text) <= max_len:
        return text
    return text[:max_len] + "..."


def build_summary_message(topic, report_path):
    """Build a summary message from the report."""
    try:
        with open(report_path, 'r', encoding='utf-8') as f:
            report = f.read()
    except:
        return None

    # Extract sections
    gpt_view = extract_section(report, "🤖 GPT 的观点")
    doubao_view = extract_section(report, "🫘 豆包的观点")
    my_view = extract_section(report, "🪨 小岩子的综合分析")

    # For deep discuss, extract round 1 as representative
    if not gpt_view:
        gpt_view = extract_section(report, "🤖 GPT")
    if not doubao_view:
        doubao_view = extract_section(report, "🫘 豆包")

    topic_short = topic[:40] + ("..." if len(topic) > 40 else "")

    msg = f"📋 AI圆桌讨论结果\n话题：{topic_short}\n\n"
    msg += f"🤖 GPT 观点：\n{truncate(gpt_view, 600)}\n\n"
    msg += f"🫘 豆包观点：\n{truncate(doubao_view, 600)}"

    return msg


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--tmp-dir', required=True)
    parser.add_argument('--topic', required=True)
    args = parser.parse_args()

    d = args.tmp_dir
    topic_short = args.topic[:30] + ("..." if len(args.topic) > 30 else "")

    # Collect screenshots
    screenshots = []
    # Deep discuss mode
    for i in range(1, 4):
        for ai, label in [("gpt", "🤖 GPT"), ("doubao", "🫘 豆包")]:
            path = os.path.join(d, f"{ai}_round{i}.png")
            if os.path.exists(path):
                round_label = ROUND_LABELS.get(i, f"第{i}轮")
                caption = f"【AI圆桌】{topic_short}\n{round_label} · {label}"
                screenshots.append((path, caption))
    # Quick answer mode
    for ai, label in [("gpt", "🤖 GPT"), ("doubao", "🫘 豆包")]:
        path = os.path.join(d, f"{ai}_screenshot.png")
        if os.path.exists(path):
            caption = f"【AI圆桌·快速问答】{topic_short} · {label}"
            screenshots.append((path, caption))

    if not screenshots:
        print("没有找到截图文件", flush=True)
        sys.exit(1)

    print(f"共找到 {len(screenshots)} 张截图，获取飞书 token...", flush=True)
    try:
        token = get_tenant_token()
    except Exception as e:
        print(f"获取 token 失败: {e}", flush=True)
        sys.exit(1)

    # 1. 先发GPT和豆包观点摘要
    report_path = os.path.join(d, "report.md")
    summary = build_summary_message(args.topic, report_path)
    if summary:
        print("发送文字摘要...", flush=True)
        send_text(token, summary)
        print("✅ 文字摘要发送成功", flush=True)

    # 2. 单独发小岩子综合分析
    synthesis_path = os.path.join(d, "synthesis.txt")
    if os.path.exists(synthesis_path):
        try:
            synthesis = open(synthesis_path, 'r', encoding='utf-8').read().strip()
            if synthesis:
                send_text(token, f"🪨 小岩子综合分析：\n\n{synthesis}")
                print("✅ 综合分析发送成功", flush=True)
        except Exception as e:
            print(f"综合分析发送失败: {e}", flush=True)
    else:
        # 从 report.md 提取综合分析
        if os.path.exists(report_path):
            try:
                report = open(report_path, 'r', encoding='utf-8').read()
                my_view = extract_section(report, "🪨 小岩子的综合分析")
                if my_view:
                    send_text(token, f"🪨 小岩子综合分析：\n\n{my_view[:1500]}")
                    print("✅ 综合分析发送成功", flush=True)
            except Exception as e:
                print(f"综合分析发送失败: {e}", flush=True)

    # 3. 再发截图
    send_text(token, f"📸 以下是原始对话截图（{len(screenshots)}张）")
    for path, caption in screenshots:
        print(f"  上传: {os.path.basename(path)}", flush=True)
        try:
            send_text(token, caption)
            image_key = upload_image(token, path)
            send_image(token, image_key)
            print(f"  ✅ 发送成功", flush=True)
        except Exception as e:
            print(f"  ❌ 失败: {e}", flush=True)

    print("所有内容发送完成 ✅", flush=True)


if __name__ == "__main__":
    main()

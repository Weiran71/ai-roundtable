#!/usr/bin/env python3
"""Send roundtable screenshots to Feishu via API."""

import argparse
import os
import sys
import json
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


def send_image_message(token, image_key, caption):
    # Send text caption first
    requests.post(
        "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json={
            "receive_id": FEISHU_USER_ID,
            "msg_type": "text",
            "content": json.dumps({"text": caption}),
        },
        timeout=10
    )
    # Send image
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
    data = resp.json()
    if data.get("code") != 0:
        raise Exception(f"发送图片失败: {data}")
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--tmp-dir', required=True)
    parser.add_argument('--topic', required=True)
    args = parser.parse_args()

    d = args.tmp_dir
    topic_short = args.topic[:30] + ("..." if len(args.topic) > 30 else "")

    # Collect screenshots in order: gpt/doubao round1, round2, round3
    screenshots = []
    for i in range(1, 4):
        for ai, label in [("gpt", "🤖 GPT"), ("doubao", "🫘 豆包")]:
            path = os.path.join(d, f"{ai}_round{i}.png")
            if os.path.exists(path):
                round_label = ROUND_LABELS.get(i, f"第{i}轮")
                caption = f"【AI圆桌】{topic_short}\n{round_label} · {label}"
                screenshots.append((path, caption))

    # 快速问答模式截图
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

    # Send intro message
    requests.post(
        "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json={
            "receive_id": FEISHU_USER_ID,
            "msg_type": "text",
            "content": json.dumps({"text": f"📸 AI圆桌原始截图\n话题：{args.topic}\n共 {len(screenshots)} 张"}),
        },
        timeout=10
    )

    for path, caption in screenshots:
        print(f"  上传: {os.path.basename(path)}", flush=True)
        try:
            image_key = upload_image(token, path)
            send_image_message(token, image_key, caption)
            print(f"  ✅ 发送成功", flush=True)
        except Exception as e:
            print(f"  ❌ 失败: {e}", flush=True)

    print("所有截图发送完成 ✅", flush=True)


if __name__ == "__main__":
    main()

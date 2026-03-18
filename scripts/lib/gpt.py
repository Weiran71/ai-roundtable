#!/usr/bin/env python3
"""Interact with GPT via camoufox - supports multi-round discussion."""

import sys
import time
import tempfile
import shutil
import argparse
import os

sys.path.insert(0, '/Users/apple/.openclaw/workspace/camoufox-env/lib/python3.14/site-packages')
from camoufox.sync_api import Camoufox


def send_and_wait(page, message):
    input_el = None
    for sel in ['#prompt-textarea', 'div[contenteditable="true"]', 'textarea']:
        try:
            el = page.wait_for_selector(sel, timeout=5000)
            if el and el.is_visible():
                input_el = el
                break
        except:
            continue

    if not input_el:
        return "ERROR: Could not find input"

    input_el.click()
    time.sleep(0.5)
    input_el.fill(message)
    time.sleep(0.5)
    page.keyboard.press("Enter")
    time.sleep(3)

    # Wait for generation to complete - try multiple stop button selectors
    generation_started = False
    for stop_sel in [
        'button[data-testid="stop-button"]',
        'button[aria-label="Stop streaming"]',
        '[class*="stop"]',
    ]:
        try:
            page.wait_for_selector(stop_sel, timeout=8000)
            generation_started = True
            page.wait_for_selector(stop_sel, state='hidden', timeout=90000)
            break
        except:
            continue

    if not generation_started:
        # Fallback: wait for composer to be re-enabled (send button appears)
        try:
            page.wait_for_selector('button[data-testid="send-button"]', timeout=60000)
        except:
            time.sleep(30)

    time.sleep(3)

    try:
        messages = page.query_selector_all('[data-message-author-role="assistant"]')
        if messages:
            text = messages[-1].inner_text().strip()
            if len(text) > 20:
                return text
        # Fallback: try .markdown selector
        mds = page.query_selector_all('.markdown')
        if mds:
            text = mds[-1].inner_text().strip()
            if len(text) > 20:
                return text
        page.screenshot(path=f"/tmp/gpt-debug-{int(time.time())}.png", full_page=False)
    except Exception as e:
        return f"ERROR: {e}"

    return "ERROR: Could not get response"


def chat_rounds(rounds, output_dir):
    """Run multiple rounds in a persistent browser session."""
    tmp_profile = tempfile.mkdtemp(prefix='camoufox-gpt-')
    try:
        with Camoufox(
            headless=True, os='macos', humanize=True,
            persistent_context=True,
            user_data_dir=tmp_profile
        ) as browser:
            page = browser.new_page()
            page.goto("https://chatgpt.com", timeout=30000)
            time.sleep(3)

            for i, question in enumerate(rounds, 1):
                print(f"[GPT] 第{i}轮...", flush=True)
                resp = send_and_wait(page, question)
                out_file = os.path.join(output_dir, f"gpt_round{i}.txt")
                with open(out_file, 'w', encoding='utf-8') as f:
                    f.write(resp)
                # 截图保存
                screenshot_file = os.path.join(output_dir, f"gpt_round{i}.png")
                try:
                    page.screenshot(path=screenshot_file, full_page=True)
                except Exception as e:
                    print(f"[GPT] 截图失败: {e}", flush=True)
                print(f"[GPT] 第{i}轮完成", flush=True)
    finally:
        shutil.rmtree(tmp_profile, ignore_errors=True)


def chat_single(message, screenshot_path=None):
    tmp_profile = tempfile.mkdtemp(prefix='camoufox-gpt-')
    try:
        with Camoufox(
            headless=True, os='macos', humanize=True,
            persistent_context=True,
            user_data_dir=tmp_profile
        ) as browser:
            page = browser.new_page()
            page.goto("https://chatgpt.com", timeout=30000)
            time.sleep(3)

            resp = send_and_wait(page, message)

            if screenshot_path:
                page.screenshot(path=screenshot_path, full_page=True)

            return resp
    finally:
        shutil.rmtree(tmp_profile, ignore_errors=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--rounds-file', help='File with one question per line')
    parser.add_argument('--output-dir', help='Directory to save round responses')
    parser.add_argument('--screenshot', help='Screenshot path (single mode)')
    parser.add_argument('message', nargs='?', default=None)
    args = parser.parse_args()

    if args.rounds_file and args.output_dir:
        with open(args.rounds_file, 'r', encoding='utf-8') as f:
            rounds = [line.strip() for line in f if line.strip()]
        chat_rounds(rounds, args.output_dir)
    else:
        msg = args.message or "你好"
        print(chat_single(msg, screenshot_path=args.screenshot))

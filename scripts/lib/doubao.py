#!/usr/bin/env python3
"""Interact with Doubao via camoufox - supports multi-round discussion."""

import sys
import time
import tempfile
import shutil
import argparse
import os

sys.path.insert(0, '/Users/apple/.openclaw/workspace/camoufox-env/lib/python3.14/site-packages')
from camoufox.sync_api import Camoufox


def clean_text(text):
    return text.encode('utf-8', errors='ignore').decode('utf-8')


def dismiss_captcha(page):
    """Try to detect and dismiss captcha if present."""
    try:
        captcha = page.query_selector('#captcha_container')
        if captcha and captcha.is_visible():
            print("[豆包] 检测到验证码，等待30秒...", flush=True)
            time.sleep(30)
            captcha = page.query_selector('#captcha_container')
            if captcha and captcha.is_visible():
                print("[豆包] 验证码仍存在，尝试跳转新对话...", flush=True)
                # 跳转到新对话页面绕过验证码
                page.goto("https://www.doubao.com/chat/", timeout=30000)
                time.sleep(5)
                captcha = page.query_selector('#captcha_container')
                if captcha and captcha.is_visible():
                    print("[豆包] 验证码持续存在，等待60秒...", flush=True)
                    time.sleep(60)
    except:
        pass


def count_bot_messages(page):
    """Count current number of bot messages on page."""
    for sel in [
        '[data-testid="bot-msg-content"]',
        '[class*="bot-message-content"]',
        '[class*="chat-message--bot"]',
        '[class*="bot-msg"]',
    ]:
        els = page.query_selector_all(sel)
        if els:
            return len(els), sel
    return 0, None


def send_and_wait(page, message, prev_msg_count=0, prev_sel=None):
    dismiss_captcha(page)

    input_el = None
    for sel in ['textarea.semi-input-textarea', 'textarea', 'div[contenteditable="true"]']:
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
    input_el.fill(clean_text(message))
    time.sleep(0.5)
    page.keyboard.press("Enter")
    time.sleep(5)

    # Wait for generation to complete
    generation_started = False
    for stop_sel in ['[data-testid="stop-button"]', 'button[aria-label="停止"]', '[class*="stop-btn"]']:
        try:
            page.wait_for_selector(stop_sel, timeout=8000)
            generation_started = True
            page.wait_for_selector(stop_sel, state='hidden', timeout=90000)
            break
        except:
            continue

    if not generation_started:
        time.sleep(25)

    time.sleep(2)

    try:
        # Try to get the LATEST bot message (not all of them)
        for sel in [
            '[data-testid="bot-msg-content"]',
            '[class*="bot-message-content"]',
            '[class*="chat-message--bot"]',
            '[class*="bot-msg"]',
        ]:
            msgs = page.query_selector_all(sel)
            if msgs and len(msgs) > prev_msg_count:
                # Get only the newest message
                text = clean_text(msgs[-1].inner_text()).strip()
                if len(text) > 50:
                    return text

        # Fallback: screenshot for debugging
        page.screenshot(path=f"/tmp/doubao-debug-{int(time.time())}.png", full_page=False)

        # Last resort: get all bot messages, return only the last new one
        all_divs = page.query_selector_all('div[class*="message"], div[class*="bot"], div[class*="assistant"]')
        candidates = []
        for div in all_divs:
            try:
                t = div.inner_text().strip()
                # Must be substantial and not contain the question we just asked
                if len(t) > 100 and message[:30] not in t:
                    candidates.append(t)
            except:
                continue
        if candidates:
            # Return the last candidate (most recent), not the longest
            return clean_text(candidates[-1][:5000])

    except Exception as e:
        return f"ERROR: {e}"

    return "ERROR: Could not get response"


def chat_rounds(rounds, output_dir):
    """Run multiple rounds in a persistent browser session with context."""
    tmp_profile = tempfile.mkdtemp(prefix='camoufox-doubao-')
    try:
        with Camoufox(
            headless=True, os='macos', humanize=True,
            persistent_context=True,
            user_data_dir=tmp_profile
        ) as browser:
            page = browser.new_page()
            page.goto("https://www.doubao.com/chat/", timeout=30000)
            time.sleep(4)

            prev_count = 0
            prev_sel = None

            for i, question in enumerate(rounds, 1):
                print(f"[豆包] 第{i}轮...", flush=True)
                try:
                    resp = send_and_wait(page, question, prev_msg_count=prev_count, prev_sel=prev_sel)
                    new_count, new_sel = count_bot_messages(page)
                    prev_count = new_count
                    if new_sel:
                        prev_sel = new_sel
                except Exception as e:
                    resp = f"ERROR: {e}"
                    print(f"[豆包] 第{i}轮异常: {e}", flush=True)
                out_file = os.path.join(output_dir, f"doubao_round{i}.txt")
                with open(out_file, 'w', encoding='utf-8') as f:
                    f.write(resp)
                # 截图保存
                screenshot_file = os.path.join(output_dir, f"doubao_round{i}.png")
                try:
                    page.screenshot(path=screenshot_file, full_page=True)
                except Exception as e:
                    print(f"[豆包] 截图失败: {e}", flush=True)
                print(f"[豆包] 第{i}轮完成", flush=True)
    finally:
        shutil.rmtree(tmp_profile, ignore_errors=True)


def chat_single(message, screenshot_path=None):
    tmp_profile = tempfile.mkdtemp(prefix='camoufox-doubao-')
    try:
        with Camoufox(
            headless=True, os='macos', humanize=True,
            persistent_context=True,
            user_data_dir=tmp_profile
        ) as browser:
            page = browser.new_page()
            page.goto("https://www.doubao.com/chat/", timeout=30000)
            time.sleep(4)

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

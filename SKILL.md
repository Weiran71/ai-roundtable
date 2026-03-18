---
name: ai-roundtable
description: AI圆桌讨论 - 调度GPT和豆包协同回答问题或深度讨论
---

# AI Roundtable

调度多个AI（GPT、豆包）协同回答问题，支持快速问答和深度讨论两种模式。

## 使用方式

### 快速问答模式
一问一答，收集各AI观点后整合：
```bash
bash ~/.openclaw/workspace/skills/skills/ai-roundtable/scripts/quick-answer.sh "问题"
```

### 深度讨论模式
3轮讨论，逐步深入：
```bash
bash ~/.openclaw/workspace/skills/skills/ai-roundtable/scripts/deep-discuss.sh "话题"
```

## 输出

两种模式都会：
1. 在终端输出完整讨论内容
2. 保存报告到 `/tmp/ai-roundtable-{timestamp}/report.md`

## 技术实现

- 使用 camoufox 控制浏览器与AI交互
- 快速模式：并行调度（节省时间）
- 深度模式：串行讨论（保持上下文）
- 自动容错处理

## 文件结构

```
ai-roundtable/
├── SKILL.md              # 本文件
├── PROJECT.md            # 项目文档
└── scripts/
    ├── quick-answer.sh   # 快速问答
    ├── deep-discuss.sh   # 深度讨论
    └── lib/
        ├── gpt.py        # GPT交互
        ├── doubao.py     # 豆包交互
        ├── generate_report.py     # 深度讨论报告生成
        └── generate_quick_report.py  # 快速问答报告生成
```

## 已知问题与修复记录（2026-03-18）

### 问题1：报告显示"无响应" ✅ 已修
- 原因：`generate_report.py` 读取文件名用的是 `gpt_r1.txt`，实际文件名是 `gpt_round1.txt`
- 修复：统一改为 `gpt_round{n}.txt` / `doubao_round{n}.txt`

### 问题2：GPT 无响应 ✅ 已修
- 原因：未登录状态下 GPT stop button 的 testid 不同，导致等待逻辑超时后直接读取（此时内容还没生成完）
- 修复：`gpt.py` 改为多 selector 轮询 stop button，fallback 改为等待 send button 重新出现

### 问题3：豆包三轮内容重复 ✅ 已修
- 原因：`send_and_wait` 的 fallback 逻辑是"取最长的 div"，第2/3轮时页面上已有第1轮完整回复（最长），导致每轮都抓到第1轮内容
- 修复：`doubao.py` 改为记录每轮前的消息数量（`prev_msg_count`），只取新增的最后一条消息，而非最长的

## 注意事项

- GPT 无需登录即可使用（未登录状态下有对话次数限制）
- 豆包无需登录即可使用
- 深度讨论模式下，GPT 和豆包各自在独立的持久 browser session 中保持上下文
- 单次完整讨论耗时约 5-10 分钟

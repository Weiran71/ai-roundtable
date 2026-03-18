# AI Roundtable - 项目文档

## 项目概述

AI 圆桌讨论技能，调度 GPT 和豆包协同回答问题或深度讨论。

## 功能列表

- ✅ 快速问答模式：一问一答，并行收集观点
- ✅ 深度讨论模式：3轮讨论，串行深入
- ⏳ 整合分析：由小岩子综合三方观点（待实现）

## 文件结构

```
ai-roundtable/
├── SKILL.md              # 技能说明文档
├── PROJECT.md            # 本文件
└── scripts/
    ├── quick-answer.sh   # 快速问答入口
    ├── deep-discuss.sh   # 深度讨论入口
    └── lib/
        ├── gpt.py        # GPT 浏览器控制
        └── doubao.py     # 豆包浏览器控制
```

## 调用方式

**快速问答：**
```bash
bash ~/.openclaw/workspace/skills/skills/ai-roundtable/scripts/quick-answer.sh "问题"
```

**深度讨论：**
```bash
bash ~/.openclaw/workspace/skills/skills/ai-roundtable/scripts/deep-discuss.sh "话题"
```

## 技术实现

### 浏览器控制
- 使用 camoufox（Firefox 内核，反检测）
- GPT profile: `/Users/apple/.openclaw/camoufox-profile`
- 豆包 profile: `/Users/apple/.openclaw/camoufox-profile-doubao`
- 无需登录，直接访问

### 并行 vs 串行
- 快速模式：并行调度，节省时间
- 深度模式：串行执行，保持上下文

### 容错机制
- 单个 AI 失败不影响其他
- 超时保护（60秒）
- 错误信息写入临时文件

## 配置项

当前硬编码，未来可配置：
- 讨论轮次（默认3轮）
- 超时时间（默认60秒）
- 参与的 AI 列表
- 输出格式

## 待优化

- [ ] 添加小岩子的观点和综合分析
- [ ] 支持自定义讨论轮次
- [ ] 支持更多 AI（Claude、文心一言）
- [ ] 优化豆包响应提取逻辑
- [ ] 添加重试机制
- [ ] 支持输出到飞书文档

## 已知问题

- 豆包响应提取可能不准确（需要测试验证）
- 深度模式的追问是硬编码的（未来改为动态生成）

## 迭代记录

- 2026-03-17：初始版本，支持快速问答和深度讨论

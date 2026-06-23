# 语音转文字校对工具

通过 LLM 自动校对语音识别产出的中文文本。修正同音词错误、标点符号、去除多余语气词。

## 安装

```bash
uv venv
uv pip install -e ".[dev]"
```

## 配置

复制 `.env.example` 为 `.env` 并填入 API 配置：

```bash
cp .env.example .env
```

```env
OPENAI_API_KEY=your-api-key
OPENAI_BASE_URL=https://api.deepseek.com/v1  # 可选，默认 OpenAI
MODEL_NAME=deepseek-chat                      # 可选，默认 gpt-4o
CHUNK_SIZE=2000                               # 可选，每段最大字符数
```

支持所有 OpenAI 兼容 API（DeepSeek、智谱、月之暗面等）。

## 使用

```bash
# 基本用法
uv run python -m proofread input.txt

# 指定输出文件
uv run python -m proofread input.md -o output.md

# 自定义每段大小
uv run python -m proofread input.txt --chunk-size 3000
```

## 功能特性

- **自动拆分长文本**：按段落/句子边界智能拆分，避免截断
- **上下文感知**：校对每段时附带上一段末尾作为上下文参考
- **变更审核报告**：自动对比校对前后差异，区分实质性修改和语气词修正
- **网络重试**：API 调用失败自动重试（指数退避）

## 输出示例

```
📖 读取文件: meeting.txt
🤖 模型: deepseek-chat
📐 每段最大字符数: 2000

  [1/3] 正在校对...
  [2/3] 正在校对...
  [3/3] 正在校对...

🔍 正在分析变更...

📝 校对完成！共处理 3 段文本。

⚠️  以下 3 处实质性修改请确认：

  第 12 行: "考虑这个按理" → "考虑这个案例"
  第 25 行: "已经部属完成" → "已经部署完成"
  第 41 行: "想要一个同志" → "想要一个通知"

✅ 另有 8 处语气词/标点修正已自动处理。

💾 校对结果已保存到: meeting_proofread.txt
```

## 测试

```bash
uv run pytest tests/ -v
```

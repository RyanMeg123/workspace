#!/bin/bash
# 处理本地视频：提取音频 -> Whisper转写 -> 流水线处理 -> 生成Notion文档

set -e

VIDEO_FILE="$1"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK_DIR="$HOME/.openclaw/workspace/DouyinNotes"
VENV_PYTHON="$SCRIPT_DIR/../venv/bin/python3"

# 检查参数
if [[ -z "$VIDEO_FILE" ]]; then
    echo "❌ 用法: process_local_video.sh <视频文件路径>"
    exit 1
fi

if [[ ! -f "$VIDEO_FILE" ]]; then
    echo "❌ 视频文件不存在: $VIDEO_FILE"
    exit 1
fi

# 创建工作目录
mkdir -p "$WORK_DIR"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BASENAME=$(basename "$VIDEO_FILE" | sed 's/\.[^.]*$//')
OUTPUT_PREFIX="$WORK_DIR/${BASENAME}_${TIMESTAMP}"

echo "🎬 开始处理视频: $VIDEO_FILE"

# Step 1: 提取音频
echo "🔊 Step 1: 提取音频..."
AUDIO_FILE="${OUTPUT_PREFIX}.mp3"

ffmpeg -i "$VIDEO_FILE" -vn -ar 16000 -ac 1 -c:a libmp3lame -q:a 2 "$AUDIO_FILE" -y 2>&1 | tail -5

if [[ ! -f "$AUDIO_FILE" ]]; then
    echo "❌ 音频提取失败"
    exit 1
fi

echo "✅ 音频提取完成: $AUDIO_FILE"

# Step 2: Whisper 语音转写
echo "📝 Step 2: 语音转写 (Whisper)..."
TRANSCRIPT_FILE="${OUTPUT_PREFIX}_transcript.txt"

$VENV_PYTHON << PYTHON_EOF
import os
from openai import OpenAI

audio_file = "$AUDIO_FILE"
output_file = "$TRANSCRIPT_FILE"

client = OpenAI()

with open(audio_file, "rb") as f:
    transcript = client.audio.transcriptions.create(
        model="whisper-1",
        file=f,
        response_format="text"
    )

with open(output_file, "w", encoding="utf-8") as f:
    f.write(transcript)

print(f"✅ 转写完成: {output_file}")
print(f"📝 字数: {len(transcript)} 字符")
PYTHON_EOF

if [[ ! -f "$TRANSCRIPT_FILE" ]]; then
    echo "❌ 转写失败"
    exit 1
fi

TRANSCRIPT=$(cat "$TRANSCRIPT_FILE")
echo "📝 转写内容预览:"
echo "${TRANSCRIPT:0:200}..."

# Step 3: AI 流水线处理
echo "🤖 Step 3: AI 流水线处理..."
STRUCTURED_FILE="${OUTPUT_PREFIX}_structured.json"

$VENV_PYTHON "$SCRIPT_DIR/pipeline_processor.py" "$TRANSCRIPT_FILE" "$BASENAME" > "$STRUCTURED_FILE"

if [[ ! -f "$STRUCTURED_FILE" ]]; then
    echo "❌ 流水线处理失败"
    exit 1
fi

echo "✅ 结构化数据生成完成"

# Step 4: 生成 Notion 文档
echo "📄 Step 4: 生成 Notion 文档..."

# Notion Parent Page ID - 需要配置
PARENT_PAGE_ID="${NOTION_PARENT_PAGE_ID:-""}"

if [[ -z "$PARENT_PAGE_ID" ]]; then
    echo "⚠️ 警告: NOTION_PARENT_PAGE_ID 未设置，请配置环境变量"
    echo "export NOTION_PARENT_PAGE_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
    exit 1
fi

$VENV_PYTHON "$SCRIPT_DIR/generate_notion_blocks.py" "$STRUCTURED_FILE" "$BASENAME" "$PARENT_PAGE_ID"

echo "✅ 处理完成！"
echo "📁 工作文件保存在: $WORK_DIR"

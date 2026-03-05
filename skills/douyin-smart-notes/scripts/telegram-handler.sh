#!/bin/bash

INPUT="$1"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOUYIN_DOWNLOADER_DIR="$HOME/.openclaw/workspace/skills/douyin-downloader"
VENV_PYTHON="$SCRIPT_DIR/../venv/bin/python3"

# 判断链接类型
if [[ "$INPUT" == *"notion.so"* ]] || [[ "$INPUT" == *"notion.site"* ]]; then
    echo "📄 检测到 Notion 链接..."
    
    # 下载视频
    VIDEO_FILE=$($VENV_PYTHON "$DOUYIN_DOWNLOADER_DIR/download_from_notion.py" "$INPUT" 2>&1 | tail -1)
    
    # 检查是否成功获取视频路径
    if [[ -f "$VIDEO_FILE" ]]; then
        echo "🎬 视频下载成功: $VIDEO_FILE"
        # 处理视频
        "$SCRIPT_DIR/process_local_video.sh" "$VIDEO_FILE"
    else
        echo "❌ 视频下载失败或路径无效: $VIDEO_FILE"
        exit 1
    fi
else
    # 抖音链接，使用原有流程
    "$SCRIPT_DIR/generate.sh" "$@"
fi

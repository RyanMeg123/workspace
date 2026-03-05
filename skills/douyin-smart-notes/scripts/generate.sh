#!/bin/bash
# 处理抖音链接 - 下载视频并处理

set -e

INPUT="$1"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK_DIR="$HOME/.openclaw/workspace/DouyinNotes"
VENV_PYTHON="$SCRIPT_DIR/../venv/bin/python3"
VENV_YT_DLP="$SCRIPT_DIR/../venv/bin/yt-dlp"

mkdir -p "$WORK_DIR"

echo "🎬 处理抖音链接: $INPUT"

# 使用虚拟环境的 yt-dlp 下载
cd "$WORK_DIR"
$VENV_YT_DLP -f "best" -o "douyin_%(id)s.%(ext)s" "$INPUT" 2>&1 | tail -10

# 找到下载的文件
VIDEO_FILE=$(ls -t douyin_*.mp4 2>/dev/null | head -1)

if [[ -z "$VIDEO_FILE" ]]; then
    echo "❌ 下载失败"
    exit 1
fi

echo "✅ 下载完成: $VIDEO_FILE"

# 调用本地视频处理
exec "$SCRIPT_DIR/process_local_video.sh" "$WORK_DIR/$VIDEO_FILE"

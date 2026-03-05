#!/bin/bash
# douyin-notion skill 主入口

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOUYIN_SMART_NOTES_DIR="$HOME/.openclaw/workspace/skills/douyin-smart-notes"

# 检查依赖
if [[ ! -d "$DOUYIN_SMART_NOTES_DIR" ]]; then
    echo "❌ 依赖缺失: douyin-smart-notes skill 不存在"
    exit 1
fi

# 调用主处理脚本
exec "$DOUYIN_SMART_NOTES_DIR/scripts/telegram-handler.sh" "$@"

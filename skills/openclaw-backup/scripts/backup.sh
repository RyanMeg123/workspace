#!/bin/bash
# OpenClaw 完整备份脚本
# 支持从备份完全恢复

set -e

# 配置
BACKUP_ROOT="/Volumes/CCHA_X64FRE/openclaw-backup"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="$BACKUP_ROOT/$DATE"
RETENTION_DAYS=30

# 检查外置 SSD 是否挂载
if [ ! -d "/Volumes/CCHA_X64FRE" ]; then
    echo "❌ 错误：外置 SSD 未挂载 /Volumes/CCHA_X64FRE"
    exit 1
fi

# 创建备份目录
mkdir -p "$BACKUP_DIR"
echo "🗄️ 开始备份 OpenClaw..."
echo "备份位置: $BACKUP_DIR"

# 1. 备份用户配置 (~/.openclaw)
echo "📁 备份用户配置..."
tar czf "$BACKUP_DIR/user-config.tar.gz" -C "$HOME" .openclaw

# 2. 备份程序文件
if [ -d "/opt/homebrew/lib/node_modules/openclaw" ]; then
    echo "📦 备份程序文件..."
    tar czf "$BACKUP_DIR/program.tar.gz" -C "/opt/homebrew/lib/node_modules" openclaw
fi

# 3. 备份 npm 全局包列表
echo "📋 备份 npm 全局包列表..."
npm list -g --depth=0 > "$BACKUP_DIR/npm-global-packages.txt" 2>/dev/null || true

# 4. 备份 openclaw CLI
if [ -f "/opt/homebrew/bin/openclaw" ]; then
    echo "🔧 备份 CLI 入口..."
    cp "/opt/homebrew/bin/openclaw" "$BACKUP_DIR/openclaw-cli"
fi

# 5. 生成恢复脚本
cat > "$BACKUP_DIR/restore.sh" << 'RESTORE_EOF'
#!/bin/bash
# OpenClaw 恢复脚本
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "🔄 OpenClaw 恢复脚本"
echo "备份来源: $SCRIPT_DIR"

if [ ! -f "$SCRIPT_DIR/user-config.tar.gz" ]; then
    echo "❌ 错误：找不到 user-config.tar.gz"
    exit 1
fi

echo "📁 恢复用户配置到 ~/.openclaw..."
if [ -d "$HOME/.openclaw" ]; then
    mv "$HOME/.openclaw" "$HOME/.openclaw.bak.$(date +%Y%m%d_%H%M%S)"
fi
tar xzf "$SCRIPT_DIR/user-config.tar.gz" -C "$HOME"

if [ -f "$SCRIPT_DIR/program.tar.gz" ]; then
    echo "📦 恢复程序文件..."
    sudo mkdir -p "/opt/homebrew/lib/node_modules"
    sudo tar xzf "$SCRIPT_DIR/program.tar.gz" -C "/opt/homebrew/lib/node_modules"
fi

if [ -f "$SCRIPT_DIR/openclaw-cli" ]; then
    echo "🔧 恢复 CLI 入口..."
    sudo cp "$SCRIPT_DIR/openclaw-cli" "/opt/homebrew/bin/openclaw"
    sudo chmod +x "/opt/homebrew/bin/openclaw"
fi

echo "✅ 恢复完成！"
echo "请检查: openclaw status"
RESTORE_EOF

chmod +x "$BACKUP_DIR/restore.sh"

# 6. 清理旧备份
find "$BACKUP_ROOT" -maxdepth 1 -type d -name "20*" -mtime +$RETENTION_DAYS -exec rm -rf {} + 2>/dev/null || true

# 更新 latest 链接
ln -sfn "$BACKUP_DIR" "$BACKUP_ROOT/latest"

echo "✅ 备份完成！"
echo "📂 位置: $BACKUP_DIR"
echo "🔗 快速访问: $BACKUP_ROOT/latest"

---
name: openclaw-backup
description: Backup and restore OpenClaw configuration, skills, credentials, and workspace to external storage. Use when the user wants to (1) Create a complete backup of their OpenClaw installation, (2) Schedule automated backups, (3) Restore OpenClaw from a backup, (4) Migrate OpenClaw to a new machine.
---

# OpenClaw Backup

Complete backup and recovery solution for OpenClaw installations.

## Capabilities

### 1. Full Backup

Creates a timestamped snapshot of:
- `~/.openclaw/` — user configs, agents, credentials, cron jobs, logs, memory
- `/opt/homebrew/lib/node_modules/openclaw/` — program files and built-in skills
- npm global packages list
- CLI entry points

### 2. Scheduled Backups

Configure automatic daily backups via cron:

```bash
# Example: Daily at 22:00
cron add job --name "OpenClaw Backup" --schedule "0 22 * * *" \
  --command "~/.openclaw/workspace/skills/openclaw-backup/scripts/backup.sh"
```

### 3. Complete Recovery

Each backup includes a self-contained restore.sh script:

```bash
cd /path/to/backup/latest
./restore.sh
```

## Usage

### One-time Backup

```bash
~/.openclaw/workspace/skills/openclaw-backup/scripts/backup.sh
```

### Requirements

- External SSD mounted at `/Volumes/CCHA_X64FRE/` (or edit script)
- ~500MB free space (varies by usage)

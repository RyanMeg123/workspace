---
name: douyin-notion
description: |
  Notion 视频笔记生成器
  从 Notion 页面中提取视频，自动：
  1. 下载视频
  2. 语音转写（Whisper）
  3. AI金字塔结构化总结
  4. 生成新的 Notion 文档
  用法: /douyin_notion <Notion页面链接>
---

# Notion 视频笔记生成器

从 Notion 页面中提取视频并生成结构化笔记。

## 使用方法

```bash
/douyin_notion https://www.notion.so/xxx/xxx-xxxxxxxxxx
```

## 工作流程

1. 解析 Notion 页面，提取视频文件
2. 下载视频到本地
3. 语音转写（OpenAI Whisper API）
4. AI 生成金字塔结构化总结
5. 创建新的 Notion 文档

## 依赖

- notion-client
- ffmpeg
- OpenAI API Key

## 配置

确保已设置环境变量：

```bash
export NOTION_API_KEY="ntn_xxx"
export OPENAI_API_KEY="sk-xxx"
```

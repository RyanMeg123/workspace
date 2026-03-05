#!/usr/bin/env python3
"""
生成 Notion Blocks 并创建文档
"""
import sys
import json
import os
from datetime import datetime

def create_notion_page(structured_data, parent_page_id):
    """创建 Notion 页面"""
    NOTION_API_KEY = os.getenv("NOTION_API_KEY", "")
    
    if not NOTION_API_KEY:
        raise ValueError("NOTION_API_KEY 环境变量未设置")
    
    import requests
    
    headers = {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Notion-Version": "2022-06-28",
        "Content-Type": "application/json"
    }
    
    # 构建页面 blocks
    blocks = build_blocks(structured_data)
    
    # 创建页面
    payload = {
        "parent": {"page_id": parent_page_id},
        "properties": {
            "title": [{"text": {"content": structured_data.get("title", "视频笔记")}}]
        },
        "children": blocks
    }
    
    response = requests.post(
        "https://api.notion.com/v1/pages",
        headers=headers,
        json=payload
    )
    
    if response.status_code == 200:
        data = response.json()
        page_url = data.get("url", "")
        print(f"✅ Notion 文档创建成功!")
        print(f"🔗 {page_url}")
        return page_url
    else:
        print(f"❌ 创建失败: {response.status_code} - {response.text}")
        return None

def build_blocks(data):
    """构建 Notion blocks"""
    blocks = []
    
    # 1. 核心结论 - Callout
    conclusion = data.get("core_conclusion", "")
    if conclusion:
        blocks.append({
            "object": "block",
            "type": "callout",
            "callout": {
                "rich_text": [{"type": "text", "text": {"content": conclusion}}],
                "icon": {"emoji": "💡"},
                "color": "blue_background"
            }
        })
    
    # 2. 关键要点
    key_points = data.get("key_points", [])
    if key_points:
        blocks.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": "🎯 关键要点"}}]
            }
        })
        for point in key_points:
            blocks.append({
                "object": "block",
                "type": "bulleted_list_item",
                "bulleted_list_item": {
                    "rich_text": [{"type": "text", "text": {"content": point}}]
                }
            })
    
    # 3. 方法表格
    methods = data.get("methods", [])
    if methods:
        blocks.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": "📋 方法总结"}}]
            }
        })
        
        # 创建表格
        table_rows = []
        for method in methods:
            table_rows.append({
                "object": "block",
                "type": "table_row",
                "table_row": {
                    "cells": [
                        [{"type": "text", "text": {"content": method.get("name", "")}}],
                        [{"type": "text", "text": {"content": method.get("description", "")[:200]}}]
                    ]
                }
            })
        
        blocks.append({
            "object": "block",
            "type": "table",
            "table": {
                "table_width": 2,
                "has_column_header": True,
                "has_row_header": False,
                "children": [
                    {
                        "object": "block",
                        "type": "table_row",
                        "table_row": {
                            "cells": [
                                [{"type": "text", "text": {"content": "方法"}}],
                                [{"type": "text", "text": {"content": "描述"}}]
                            ]
                        }
                    }
                ] + table_rows
            }
        })
    
    # 4. 详细方法 - Toggle 块
    if methods:
        blocks.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": "🔍 详细方法"}}]
            }
        })
        
        for method in methods:
            steps = method.get("steps", [])
            step_text = "\n".join([f"{i+1}. {step}" for i, step in enumerate(steps)]) if steps else "暂无步骤"
            
            blocks.append({
                "object": "block",
                "type": "toggle",
                "toggle": {
                    "rich_text": [{"type": "text", "text": {"content": method.get("name", "")}}],
                    "children": [
                        {
                            "object": "block",
                            "type": "paragraph",
                            "paragraph": {
                                "rich_text": [{"type": "text", "text": {"content": method.get("description", "")}}]
                            }
                        },
                        {
                            "object": "block",
                            "type": "paragraph",
                            "paragraph": {
                                "rich_text": [{"type": "text", "text": {"content": step_text}}]
                            }
                        }
                    ]
                }
            })
    
    # 5. 核心洞察
    insights = data.get("insights", [])
    if insights:
        blocks.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": "💎 核心洞察"}}]
            }
        })
        for insight in insights:
            blocks.append({
                "object": "block",
                "type": "quote",
                "quote": {
                    "rich_text": [{"type": "text", "text": {"content": insight}}]
                }
            })
    
    # 6. 相关资源
    resources = data.get("resources", [])
    if resources:
        blocks.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": "📚 相关资源"}}]
            }
        })
        for resource in resources:
            blocks.append({
                "object": "block",
                "type": "bulleted_list_item",
                "bulleted_list_item": {
                    "rich_text": [{"type": "text", "text": {"content": resource}}]
                }
            })
    
    # 7. 生成时间
    blocks.append({
        "object": "block",
        "type": "divider",
        "divider": {}
    })
    blocks.append({
        "object": "block",
        "type": "paragraph",
        "paragraph": {
            "rich_text": [
                {"type": "text", "text": {"content": f"🤖 由 OpenClaw 自动生成于 {datetime.now().strftime('%Y-%m-%d %H:%M')}"}, "annotations": {"italic": True, "color": "gray"}}
            ]
        }
    })
    
    return blocks

def main():
    if len(sys.argv) < 4:
        print("用法: python3 generate_notion_blocks.py <结构化JSON文件> <标题> <父页面ID>")
        sys.exit(1)
    
    structured_file = sys.argv[1]
    title = sys.argv[2]
    parent_page_id = sys.argv[3]
    
    with open(structured_file, 'r', encoding='utf-8') as f:
        structured_data = json.load(f)
    
    # 如果标题不同，使用传入的标题
    if title:
        structured_data["title"] = title
    
    page_url = create_notion_page(structured_data, parent_page_id)
    
    if page_url:
        print(f"\n✅ 完成! Notion 页面: {page_url}")
    else:
        print("\n❌ 创建 Notion 页面失败")
        sys.exit(1)

if __name__ == "__main__":
    main()

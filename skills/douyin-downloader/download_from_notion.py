#!/usr/bin/env python3
"""
从 Notion 页面提取视频链接并下载
"""
import sys
import os
import re
import requests
from urllib.parse import urlparse, parse_qs, unquote

NOTION_API_KEY = os.getenv("NOTION_API_KEY", "")
DOWNLOAD_DIR = os.path.expanduser("~/.openclaw/workspace/DouyinNotes")

def extract_page_id(notion_url):
    """从 Notion URL 提取页面 ID"""
    # 处理标准 notion.so URL
    match = re.search(r'([a-f0-9]{32})', notion_url)
    if match:
        return match.group(1)
    
    # 处理 notion.site URL
    parsed = urlparse(notion_url)
    path_parts = parsed.path.split('-')
    if len(path_parts) > 1:
        page_id = path_parts[-1]
        if len(page_id) == 32:
            return page_id
    
    return None

def get_page_blocks(page_id):
    """获取 Notion 页面内容"""
    headers = {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Notion-Version": "2022-06-28",
        "Content-Type": "application/json"
    }
    
    url = f"https://api.notion.com/v1/blocks/{page_id}/children"
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        return response.json().get("results", [])
    else:
        print(f"❌ 获取页面失败: {response.status_code} - {response.text}")
        return []

def extract_video_url(blocks):
    """从 blocks 中提取视频 URL"""
    video_urls = []
    
    # 视频域名列表
    video_domains = ['douyin', 'tiktok', 'youtube', '365yg', 'ixigua', 'bilibili', 'youtu.be']
    
    for block in blocks:
        block_type = block.get("type")
        
        # 直接视频块
        if block_type == "video":
            video_data = block.get("video", {})
            if "external" in video_data:
                video_urls.append(video_data["external"].get("url", ""))
            elif "file" in video_data:
                video_urls.append(video_data["file"].get("url", ""))
        
        # 嵌入块
        elif block_type == "embed":
            embed_url = block.get("embed", {}).get("url", "")
            if embed_url and any(domain in embed_url for domain in video_domains):
                video_urls.append(embed_url)
        
        # 链接块
        elif block_type == "link_to_page" or block_type == "bookmark":
            url = block.get(block_type, {}).get("url", "")
            if url:
                video_urls.append(url)
        
        # 段落块 - 提取其中的链接
        elif block_type == "paragraph":
            rich_text = block.get("paragraph", {}).get("rich_text", [])
            for text_item in rich_text:
                link_url = text_item.get("text", {}).get("link", {}).get("url", "")
                if link_url and any(domain in link_url for domain in video_domains):
                    video_urls.append(link_url)
                # 检查纯文本内容是否包含视频URL
                plain_text = text_item.get("plain_text", "")
                if plain_text:
                    # 查找 URL 模式
                    url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
                    found_urls = re.findall(url_pattern, plain_text)
                    for url in found_urls:
                        if any(domain in url for domain in video_domains):
                            video_urls.append(url)
        
        # 递归检查子块
        if block.get("has_children", False):
            child_blocks = get_child_blocks(block.get("id"))
            video_urls.extend(extract_video_url(child_blocks))
    
    return [url for url in video_urls if url]

def get_child_blocks(block_id):
    """获取子块"""
    headers = {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Notion-Version": "2022-06-28"
    }
    
    url = f"https://api.notion.com/v1/blocks/{block_id}/children"
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        return response.json().get("results", [])
    return []

def download_video(url, output_dir):
    """下载视频文件"""
    import subprocess
    
    os.makedirs(output_dir, exist_ok=True)
    
    # 使用虚拟环境的 yt-dlp
    VENV_YT_DLP = os.path.expanduser("~/.openclaw/workspace/skills/douyin-smart-notes/venv/bin/yt-dlp")
    
    # 如果是直接视频 URL，直接下载
    if url.endswith(('.mp4', '.mov', '.avi')):
        filename = f"video_{os.path.basename(urlparse(url).path)}"
    else:
        # 使用 yt-dlp 下载
        timestamp = os.urandom(4).hex()
        output_path = os.path.join(output_dir, f"video_{timestamp}.mp4")
        
        try:
            result = subprocess.run(
                [VENV_YT_DLP, "-f", "best", "-o", output_path, url],
                capture_output=True,
                text=True,
                timeout=300
            )
            if result.returncode == 0:
                print(f"✅ 视频下载完成: {output_path}")
                return output_path
            else:
                print(f"❌ 下载失败: {result.stderr}")
                return None
        except Exception as e:
            print(f"❌ 下载出错: {e}")
            return None
    
    # 直接下载
    try:
        response = requests.get(url, stream=True, timeout=60)
        if response.status_code == 200:
            output_path = os.path.join(output_dir, filename)
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            print(f"✅ 视频下载完成: {output_path}")
            return output_path
    except Exception as e:
        print(f"❌ 下载出错: {e}")
    
    return None

def main():
    if len(sys.argv) < 2:
        print("用法: python3 download_from_notion.py <Notion页面链接>")
        sys.exit(1)
    
    notion_url = sys.argv[1]
    print(f"📄 解析 Notion 页面: {notion_url}")
    
    # 提取页面 ID
    page_id = extract_page_id(notion_url)
    if not page_id:
        print("❌ 无法提取页面 ID")
        sys.exit(1)
    
    print(f"🔍 页面 ID: {page_id}")
    
    # 获取页面内容
    blocks = get_page_blocks(page_id)
    if not blocks:
        print("❌ 页面为空或无法访问")
        sys.exit(1)
    
    # 提取视频链接
    video_urls = extract_video_url(blocks)
    if not video_urls:
        print("❌ 未找到视频链接")
        sys.exit(1)
    
    print(f"🎬 找到 {len(video_urls)} 个视频链接")
    
    # 下载视频
    downloaded = []
    for url in video_urls:
        print(f"⬇️ 正在下载: {url}")
        video_path = download_video(url, DOWNLOAD_DIR)
        if video_path:
            downloaded.append(video_path)
            print(f"📁 {video_path}")
    
    if downloaded:
        print(f"\n✅ 成功下载 {len(downloaded)} 个视频")
        # 输出最后一个视频路径供下游使用
        print(downloaded[-1])
    else:
        print("❌ 所有视频下载失败")
        sys.exit(1)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
五步流水线处理器：清洗 → 术语规范化 → 结构化提取 → 生成图表 → 质量校验
"""
import sys
import json
import re
import os
from pathlib import Path

class VideoProcessor:
    def __init__(self):
        self.term_dict = self.load_term_dict()
    
    def load_term_dict(self):
        """加载术语字典"""
        config_path = Path(__file__).parent.parent / "config" / "term_dict.json"
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def step1_clean(self, text):
        """Step 1: 清洗文本"""
        # 去除多余空白
        text = re.sub(r'\s+', ' ', text)
        # 去除特殊字符
        text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f]', '', text)
        # 去除重复标点
        text = re.sub(r'([。！？，；：])\1+', r'\1', text)
        # 去除语气词重复
        text = re.sub(r'(啊|呢|吧|吗|哦|哈)\1+', r'\1', text)
        return text.strip()
    
    def step2_normalize(self, text):
        """Step 2: 术语规范化"""
        for standard, variants in self.term_dict.items():
            for variant in variants:
                text = text.replace(variant, standard)
        return text
    
    def step3_extract(self, text, title):
        """Step 3: 结构化提取 - 使用 GPT 生成金字塔结构"""
        import openai
        
        prompt = f"""请分析以下视频转写内容，提取核心信息并以金字塔结构输出：

视频标题: {title}

转写内容:
{text[:8000]}

请输出以下结构的 JSON：
{{
    "title": "视频标题",
    "core_conclusion": "核心结论（一句话总结）",
    "key_points": [
        "要点1",
        "要点2", 
        "要点3"
    ],
    "methods": [
        {{
            "name": "方法1名称",
            "description": "方法描述",
            "steps": ["步骤1", "步骤2"]
        }}
    ],
    "insights": [
        "洞察1",
        "洞察2"
    ],
    "resources": [
        "相关资源/工具"
    ]
}}

要求：
1. 提取的内容必须来自转写文本，不要编造
2. 方法数量建议 3-5 种
3. 核心结论要简洁有力
4. 直接输出 JSON，不要 Markdown 代码块
"""
        
        try:
            client = openai.OpenAI()
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "你是一个专业的内容分析师，擅长从视频中提取结构化知识。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            result = response.choices[0].message.content
            # 尝试提取 JSON
            json_match = re.search(r'\{[\s\S]*\}', result)
            if json_match:
                return json.loads(json_match.group())
            else:
                return json.loads(result)
        except Exception as e:
            print(f"⚠️ 结构化提取失败: {e}", file=sys.stderr)
            # 返回基础结构
            return {
                "title": title,
                "core_conclusion": "未能提取核心结论",
                "key_points": ["内容处理中..."],
                "methods": [],
                "insights": [],
                "resources": []
            }
    
    def step4_generate_charts(self, structured_data):
        """Step 4: 生成图表数据"""
        # 生成方法对比表
        methods_table = []
        for i, method in enumerate(structured_data.get("methods", []), 1):
            methods_table.append({
                "number": i,
                "name": method.get("name", f"方法{i}"),
                "description": method.get("description", "")[:100]
            })
        
        # 生成流程图数据 (Mermaid)
        mermaid = self.generate_mermaid(structured_data)
        
        return methods_table, mermaid
    
    def generate_mermaid(self, data):
        """生成 Mermaid 流程图"""
        methods = data.get("methods", [])
        if len(methods) < 2:
            return ""
        
        diagram = ["graph TD"]
        diagram.append(f'    A[{data.get("title", "主题")}]')
        
        for i, method in enumerate(methods):
            node = chr(66 + i)  # B, C, D...
            diagram.append(f'    A --> {node}[{method.get("name", f"方法{i+1}")}]')
        
        return "\n".join(diagram)
    
    def step5_quality_check(self, structured_data):
        """Step 5: 质量校验"""
        issues = []
        
        # 检查核心结论
        conclusion = structured_data.get("core_conclusion", "")
        if not conclusion or len(conclusion) < 10:
            issues.append("核心结论为空或过短")
        elif any(x in conclusion.lower() for x in [".mp4", ".mov", "视频", "file"]):
            issues.append("核心结论包含文件名")
        
        # 检查方法数量
        methods = structured_data.get("methods", [])
        if len(methods) < 2:
            issues.append(f"方法数量不足 ({len(methods)} 个，建议至少3种)")
        
        # 检查内容质量
        all_text = json.dumps(structured_data)
        # 简单的错字率估算（重复字符比例）
        repeat_chars = len(re.findall(r'(.)\1{2,}', all_text))
        if len(all_text) > 0 and repeat_chars / len(all_text) > 0.02:
            issues.append("内容重复字符过多")
        
        passed = len(issues) == 0
        return passed, issues
    
    def process(self, raw_transcript, title, max_retries=2):
        """执行完整流水线"""
        for attempt in range(max_retries + 1):
            print(f"🔄 流水线执行 (尝试 {attempt + 1}/{max_retries + 1})...", file=sys.stderr)
            
            # Step 1: 清洗
            cleaned = self.step1_clean(raw_transcript)
            
            # Step 2: 术语规范化
            normalized = self.step2_normalize(cleaned)
            
            # Step 3: 结构化提取
            structured = self.step3_extract(normalized, title)
            
            # Step 4: 生成图表
            table, diagram = self.step4_generate_charts(structured)
            structured["methods_table"] = table
            structured["mermaid_diagram"] = diagram
            
            # Step 5: 质量校验
            passed, issues = self.step5_quality_check(structured)
            
            if passed:
                print("✅ 质量校验通过", file=sys.stderr)
                return structured
            else:
                print(f"⚠️ 质量校验未通过: {', '.join(issues)}", file=sys.stderr)
                if attempt < max_retries:
                    print("🔄 重新处理...", file=sys.stderr)
                else:
                    print("❌ 达到最大重试次数，使用当前结果", file=sys.stderr)
                    return structured
        
        return structured

def main():
    if len(sys.argv) < 3:
        print("用法: python3 pipeline_processor.py <转写文件> <标题>")
        sys.exit(1)
    
    transcript_file = sys.argv[1]
    title = sys.argv[2]
    
    with open(transcript_file, 'r', encoding='utf-8') as f:
        raw_transcript = f.read()
    
    processor = VideoProcessor()
    result = processor.process(raw_transcript, title)
    
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Query - 基于笔记库问答脚本"""

import os
import sys
import argparse
from pathlib import Path
import re

VAULT_PATH = Path("/root/workspace/knowage_mgr")
SEARCH_DIRS = [
    VAULT_PATH / "01_Projects",
    VAULT_PATH / "02_Areas",
    VAULT_PATH / "03_Resources",
    VAULT_PATH / "Daily"
]


def extract_frontmatter(content: str) -> dict:
    """提取 YAML frontmatter"""
    if not content.startswith("---"):
        return {}
    
    try:
        end = content.index("---", 3)
        yaml_content = content[3:end].strip()
        
        metadata = {}
        for line in yaml_content.split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                metadata[key.strip()] = value.strip().strip('[]').strip()
        
        return metadata
    except ValueError:
        return {}


def search_notes_by_keyword(keyword: str) -> list:
    """根据关键词搜索笔记"""
    results = []
    
    for search_dir in SEARCH_DIRS:
        if not search_dir.exists():
            continue
        
        for md_file in search_dir.rglob("*.md"):
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if keyword.lower() in content.lower():
                    metadata = extract_frontmatter(content)
                    
                    # 提取标题
                    title_match = re.search(r'^#\s+(.+)', content, re.MULTILINE)
                    title = title_match.group(1) if title_match else "无标题"
                    
                    # 提取正文
                    body_start = content.find("---", 3)
                    if body_start != -1:
                        body = content[body_start + 3:].strip()
                        body = re.sub(r'^#\s+.+', '', body, count=1).strip()
                    else:
                        body = content
                    
                    results.append({
                        'path': md_file,
                        'title': title,
                        'content': body,
                        'tags': metadata.get('tags', '')
                    })
            except Exception:
                continue
    
    return results


def answer_question(question: str) -> dict:
    """基于笔记库回答问题"""
    # 提取关键词
    keywords = []
    question_lower = question.lower()
    
    # 简单的关键词提取
    if '什么' in question_lower or '如何' in question_lower:
        # 提取中文关键词
        import re
        cn_keywords = re.findall(r'[\u4e00-\u9fff]+', question)
        keywords = cn_keywords[1:] if cn_keywords else []
    else:
        import re
        cn_keywords = re.findall(r'[\u4e00-\u9fff]+', question)
        keywords = cn_keywords
    
    if not keywords:
        keywords = [question]
    
    # 搜索相关笔记
    all_results = []
    for keyword in keywords:
        results = search_notes_by_keyword(keyword)
        all_results.extend(results)
    
    # 去重
    seen = set()
    unique_results = []
    for r in all_results:
        key = str(r['path'])
        if key not in seen:
            seen.add(key)
            unique_results.append(r)
    
    return {
        'question': question,
        'keywords': keywords,
        'notes': unique_results
    }


def format_answer(result: dict) -> str:
    """格式化答案"""
    output = ["=" * 60]
    output.append(f"问题: {result['question']}")
    output.append("=" * 60)
    output.append("")
    
    if not result['notes']:
        output.append("笔记库中没有找到相关信息")
        return "\n".join(output)
    
    output.append("基于你的笔记库，以下是相关信息：")
    output.append("")
    
    for i, note in enumerate(result['notes'], 1):
        output.append(f"{i}. {note['title']}")
        output.append(f"   位置: {note['path'].relative_to(VAULT_PATH)}")
        
        # 提取相关段落（包含关键词的行）
        content_lines = note['content'].split('\n')
        relevant_lines = []
        for keyword in result['keywords']:
            for line in content_lines:
                if keyword.lower() in line.lower() and line.strip():
                    relevant_lines.append(f"   - {line.strip()}")
        
        if relevant_lines:
            for line in relevant_lines[:3]:  # 最多3行
                output.append(line)
        else:
            summary = note['content'][:100]
            output.append(f"   {summary}...")
        
        output.append("")
    
    return "\n".join(output)


def main():
    parser = argparse.ArgumentParser(description="Query - 知识问答脚本")
    parser.add_argument('question', help='问题')
    parser.add_argument('--json', action='store_true', help='JSON 输出')
    args = parser.parse_args()
    
    result = answer_question(args.question)
    
    if args.json:
        # 简化输出用于 JSON
        result['notes'] = [{'title': n['title'], 'path': str(n['path'])} for n in result['notes']]
        import json
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_answer(result))


if __name__ == "__main__":
    main()

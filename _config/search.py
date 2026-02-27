#!/usr/bin/env python3
"""Search - 搜索笔记脚本"""

import os
import sys
import argparse
from pathlib import Path
from typing import List, Tuple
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
                metadata[key.strip()] = value.strip()
        
        return metadata
    except ValueError:
        return {}


def calculate_match_score(content: str, keyword: str, metadata: dict) -> float:
    """计算匹配分数"""
    keyword_lower = keyword.lower()
    content_lower = content.lower()
    
    score = 0.0
    
    # 标题匹配（权重最高）
    title_match = re.search(r'^#\s+(.+)', content, re.MULTILINE)
    if title_match:
        title = title_match.group(1).lower()
        if keyword_lower in title:
            score += 50.0
            if keyword_lower == title:
                score += 30.0
    
    # 标签匹配
    tags = metadata.get('tags', '[]')
    if keyword_lower in tags.lower():
        score += 30.0
    
    # 内容匹配
    count = content_lower.count(keyword_lower)
    score += count * 5.0
    
    return score


def search_notes(keyword: str) -> List[Tuple[float, Path, str, dict]]:
    """搜索笔记"""
    results = []
    
    for search_dir in SEARCH_DIRS:
        if not search_dir.exists():
            continue
        
        for md_file in search_dir.rglob("*.md"):
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                metadata = extract_frontmatter(content)
                score = calculate_match_score(content, keyword, metadata)
                
                if score > 0:
                    results.append((score, md_file, content, metadata))
            except Exception:
                continue
    
    # 按分数降序排序
    results.sort(key=lambda x: x[0], reverse=True)
    return results


def format_results(results: List[Tuple[float, Path, str, dict]], keyword: str) -> str:
    """格式化搜索结果"""
    if not results:
        return f"未找到包含 '{keyword}' 的笔记"
    
    output = ["=" * 60]
    output.append(f"找到 {len(results)} 条相关笔记：")
    output.append("=" * 60)
    output.append("")
    
    for i, (score, filepath, content, metadata) in enumerate(results[:10], 1):
        # 提取标题
        title_match = re.search(r'^#\s+(.+)', content, re.MULTILINE)
        title = title_match.group(1) if title_match else "无标题"
        
        # 提取摘要
        body_start = content.find("---", 3)
        if body_start != -1:
            body = content[body_start + 3:].strip()
            # 移除标题行
            body = re.sub(r'^#\s+.+', '', body, count=1).strip()
            summary = body[:150] + "..." if len(body) > 150 else body
        else:
            summary = content[:150] + "..." if len(content) > 150 else content
        
        tags = metadata.get('tags', '[]')
        created = metadata.get('created', '未知')
        
        output.append(f"{i}. {title}")
        output.append(f"   位置: {filepath.relative_to(VAULT_PATH)}")
        output.append(f"   匹配度: {score:.0f}")
        output.append(f"   标签: {tags}")
        output.append(f"   创建: {created}")
        output.append(f"   摘要: {summary}")
        output.append("")
    
    return "\n".join(output)


def main():
    parser = argparse.ArgumentParser(description="Search - 搜索笔记脚本")
    parser.add_argument('keyword', help='搜索关键词')
    args = parser.parse_args()
    
    results = search_notes(args.keyword)
    print(format_results(results, args.keyword))


if __name__ == "__main__":
    main()

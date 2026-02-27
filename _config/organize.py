#!/usr/bin/env python3
"""Organize - 整理 Inbox 笔记脚本"""

import os
import sys
import argparse
from pathlib import Path
import re
import json

VAULT_PATH = Path("/root/workspace/knowage_mgr")
INBOX_PATH = VAULT_PATH / "Inbox"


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


def analyze_note(content: str, metadata: dict) -> dict:
    """分析笔记并推荐分类"""
    tags = metadata.get('tags', '')
    if not tags:
        tags_str = ''
    else:
        tags_str = tags.lower()
    
    content_lower = content.lower()
    
    # 分析关键词
    keywords = {
        'project': ['项目', 'project', '任务', 'task', '里程碑', 'milestone'],
        'area': ['学习', 'learn', '领域', 'area', '研究', 'research'],
        'resource': ['文章', 'article', '书籍', 'book', '视频', 'video', '资源', 'resource'],
        'meeting': ['会议', 'meeting', '讨论', 'discussion']
    }
    
    scores = {}
    for category, words in keywords.items():
        scores[category] = sum(1 for word in words if word in content_lower or word in tags_str)
    
    # 决定目标目录
    target_dir = None
    reason = ""
    
    if scores['project'] >= 2:
        target_dir = "01_Projects"
        reason = "内容包含项目相关关键词"
    elif scores['meeting'] > 0:
        target_dir = "01_Projects"  # 会议通常关联项目
        reason = "会议记录，建议关联到项目"
    elif scores['area'] > 0:
        target_dir = "02_Areas"
        reason = "属于领域知识"
    elif scores['resource'] > 0:
        target_dir = "03_Resources"
        reason = "属于参考资源"
    else:
        target_dir = "02_Areas"
        reason = "默认分类到领域知识"
    
    # 推荐子目录
    subdirs = []
    
    # 根据标签推荐子目录
    if 'python' in tags_str or 'python' in content_lower:
        subdirs.append('编程/Python')
    elif '机器学习' in content_lower or 'machine learning' in content_lower or 'ml' in tags_str:
        subdirs.append('机器学习')
    elif '前端' in content_lower or 'frontend' in tags_str:
        subdirs.append('前端开发')
    elif '后端' in content_lower or 'backend' in tags_str:
        subdirs.append('后端开发')
    
    if not subdirs:
        subdirs.append('通用')
    
    target_path = VAULT_PATH / target_dir / subdirs[0]
    
    return {
        'target_dir': str(target_path),
        'reason': reason,
        'subdirs': subdirs
    }


def get_inbox_notes() -> list:
    """获取 Inbox 中的笔记"""
    return sorted(INBOX_PATH.glob("*.md"))


def organize_notes(dry_run: bool = False) -> dict:
    """整理笔记"""
    notes = get_inbox_notes()
    
    if not notes:
        return {'status': 'empty', 'message': 'Inbox 中没有笔记需要整理'}
    
    results = []
    
    for note_file in notes:
        with open(note_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        metadata = extract_frontmatter(content)
        analysis = analyze_note(content, metadata)
        
        results.append({
            'file': str(note_file),
            'name': note_file.name,
            'target': analysis['target_dir'],
            'reason': analysis['reason']
        })
    
    return {
        'status': 'success',
        'notes': results
    }


def format_results(results: dict) -> str:
    """格式化结果"""
    if results['status'] == 'empty':
        return results['message']
    
    output = ["=" * 60]
    output.append("正在分析 Inbox 中的笔记...")
    output.append("=" * 60)
    output.append("")
    
    for i, note in enumerate(results['notes'], 1):
        output.append(f"笔记 {i}: {note['name']}")
        output.append(f"  文件: {note['file']}")
        output.append(f"  推荐位置: {note['target']}")
        output.append(f"  理由: {note['reason']}")
        output.append("")
    
    output.append("=" * 60)
    output.append("整理方案:")
    output.append("=" * 60)
    output.append("")
    
    for i, note in enumerate(results['notes'], 1):
        output.append(f"  {i}. {note['name']}")
        output.append(f"     → {note['target']}")
    
    output.append("")
    output.append("提示: 这里的目标是展示 AI 推荐的分类方案")
    output.append("实际执行移动操作需要用户确认 (开发中)")
    
    return "\n".join(output)


def main():
    parser = argparse.ArgumentParser(description="Organize - 整理 Inbox 笔记脚本")
    parser.add_argument('--dry-run', action='store_true', help='仅分析，不执行')
    parser.add_argument('--json', action='store_true', help='JSON 输出')
    args = parser.parse_args()
    
    results = organize_notes(dry_run=args.dry_run)
    
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print(format_results(results))


if __name__ == "__main__":
    main()

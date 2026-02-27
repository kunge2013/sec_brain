"""
Capture Command - Quick note capture
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

from .base import BaseCommand
from ..core.models import Note


class CaptureCommand(BaseCommand):
    """快速捕获命令类"""

    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行捕获命令"""
        content = kwargs.get('content')
        title = kwargs.get('title')
        tags = kwargs.get('tags', [])
        dry_run = kwargs.get('dry_run', False)
        to_organize = kwargs.get('to_organize', '')
        related_links = kwargs.get('related_links', [])

        if not content:
            return {
                'status': 'error',
                'message': '内容不能为空'
            }

        # 创建笔记对象
        note = Note(
            title=title or self._extract_title(content),
            body=content,
            tags=tags,
            to_organize=to_organize,
            related_links=related_links
        )

        # 预览模式
        if dry_run:
            return {
                'status': 'preview',
                'title': note.content.title,
                'tags': note.metadata.tags,
                'content_preview': content[:100] + "..." if len(content) > 100 else content,
                'full_content': note.to_string()
            }

        # 保存笔记
        filepath = self.vault.save_note(note)

        return {
            'status': 'success',
            'filepath': str(filepath),
            'relative_path': str(filepath.relative_to(self.vault.vault_path)),
            'title': note.content.title,
            'tags': note.metadata.tags
        }

    def format_result(self, result: Dict[str, Any], output_format: str = "text") -> str:
        """格式化结果"""
        if output_format == "json":
            import json
            return json.dumps(result, ensure_ascii=False, indent=2)

        if result['status'] == 'success':
            lines = ["✓ 笔记已保存"]
            if 'filepath' in result:
                lines.append(f"  文件: {result['filepath']}")
            if 'title' in result:
                lines.append(f"  标题: {result['title']}")
            if 'tags' in result and result['tags']:
                lines.append(f"  标签: {', '.join(result['tags'])}")
            return "\n".join(lines)

        elif result['status'] == 'preview':
            output = ["[预览] 将创建以下笔记:"]
            output.append("")
            if 'title' in result:
                output.append(f"标题: {result['title']}")
            if 'tags' in result and result['tags']:
                output.append(f"标签: {', '.join(result['tags'])}")
            if 'content_preview' in result:
                output.append(f"内容: {result['content_preview']}")
            return "\n".join(output)

        elif result['status'] == 'error':
            return f"✗ 错误: {result.get('message', 'Unknown error')}"

        return str(result)

    def _extract_title(self, content: str) -> str:
        """从内容提取标题"""
        first_line = content.split('\n')[0].strip()
        return first_line[:50] if first_line else "Untitled"

"""
Daily Command - Create and manage daily notes
"""

from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime

from .base import BaseCommand
from ..core.parser import MarkdownParser


class DailyCommand(BaseCommand):
    """每日笔记命令类"""

    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行每日笔记命令"""
        action = kwargs.get('action', 'create')
        date_str = kwargs.get('date')

        if action == 'create':
            date = self._parse_date(date_str) if date_str else None
            filepath = self.vault.create_daily_note(date)

            # 读取创建的笔记
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            parser = MarkdownParser()
            metadata = parser.parse_frontmatter(content)
            title = parser.extract_title(content)

            return {
                'status': 'success',
                'filepath': str(filepath),
                'relative_path': str(filepath.relative_to(self.vault.vault_path)),
                'title': title,
                'date': metadata.get('date', ''),
                'created': metadata.get('created', '')
            }

        elif action == 'today':
            filepath = self.vault.get_today_note()

            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            parser = MarkdownParser()
            metadata = parser.parse_frontmatter(content)
            title = parser.extract_title(content)

            return {
                'status': 'success',
                'filepath': str(filepath),
                'relative_path': str(filepath.relative_to(self.vault.vault_path)),
                'title': title,
                'date': metadata.get('date', ''),
                'created': metadata.get('created', ''),
                'content': content
            }

        elif action == 'list':
            notes = self._list_daily_notes(kwargs.get('limit', 10))

            return {
                'status': 'success',
                'count': len(notes),
                'notes': notes
            }

        else:
            return {
                'status': 'error',
                'message': f"Unknown action: {action}"
            }

    def format_result(self, result: Dict[str, Any], output_format: str = "text") -> str:
        """格式化结果"""
        if output_format == "json":
            import json
            return json.dumps(result, ensure_ascii=False, indent=2)

        if result['status'] == 'error':
            return f"✗ 错误: {result.get('message', 'Unknown error')}"

        if result.get('action') == 'list' or 'notes' in result:
            return self._format_note_list(result['notes'])

        if 'content' in result:
            # 显示完整内容
            return result['content']

        # 简单结果显示
        lines = ["✓ 每日笔记操作成功"]
        if 'filepath' in result:
            lines.append(f"  文件: {result['filepath']}")
        if 'title' in result:
            lines.append(f"  标题: {result['title']}")
        if 'date' in result:
            lines.append(f"  日期: {result['date']}")

        return "\n".join(lines)

    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """解析日期字符串"""
        try:
            return datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            try:
                return datetime.strptime(date_str, "%Y/%m/%d")
            except ValueError:
                try:
                    return datetime.strptime(date_str, "%Y%m%d")
                except ValueError:
                    return None

    def _list_daily_notes(self, limit: int) -> List[Dict[str, Any]]:
        """列出每日笔记"""
        parser = MarkdownParser()
        notes = []

        for note_file in sorted(self.vault.daily_path.glob("*.md"), reverse=True):
            if len(notes) >= limit:
                break

            try:
                with open(note_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                metadata = parser.parse_frontmatter(content)
                title = parser.extract_title(content)

                notes.append({
                    'path': str(note_file),
                    'relative_path': str(note_file.relative_to(self.vault.vault_path)),
                    'title': title,
                    'date': metadata.get('date', ''),
                    'created': metadata.get('created', '')
                })
            except Exception:
                continue

        return notes

    def _format_note_list(self, notes: List[Dict[str, Any]]) -> str:
        """格式化笔记列表"""
        if not notes:
            return "没有找到每日笔记"

        output = [f"每日笔记 ({len(notes)} 篇)"]
        output.append("=" * 80)
        output.append("")

        for i, note in enumerate(notes, 1):
            title = note.get('title', '无标题')
            path = note.get('relative_path', '')
            date = note.get('date', '')

            output.append(f"{i}. {title}")
            if date:
                output.append(f"   📅 {date}")
            output.append(f"   📁 {path}")
            output.append("")

        return "\n".join(output)

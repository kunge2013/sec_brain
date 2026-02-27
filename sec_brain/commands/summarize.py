"""
Summarize Command - Summarize notes
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import re

from .base import BaseCommand
from ..core.parser import MarkdownParser


class SummarizeCommand(BaseCommand):
    """笔记总结命令类"""

    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行总结命令"""
        note_path = kwargs.get('note')
        inbox = kwargs.get('inbox', False)
        directory = kwargs.get('dir')
        max_length = kwargs.get('max_length', 200)

        if note_path:
            return self._summarize_note(note_path, max_length)
        elif inbox:
            return self._summarize_inbox(max_length)
        elif directory:
            return self._summarize_directory(directory, max_length)
        else:
            return {
                'status': 'error',
                'message': '请指定 --note, --inbox, 或 --dir'
            }

    def format_result(self, result: Dict[str, Any], output_format: str = "text") -> str:
        """格式化结果"""
        if output_format == "json":
            import json
            return json.dumps(result, ensure_ascii=False, indent=2)

        if result['status'] == 'error':
            return f"✗ 错误: {result.get('message', 'Unknown error')}"

        if 'note' in result:
            # 单个笔记摘要
            return self.formatter.format_summary(result['note'])

        if 'notes' in result:
            # 批量摘要
            return self.formatter.format_summary_batch(result['notes'])

        return str(result)

    def _summarize_note(self, note_path: str, max_length: int) -> Dict[str, Any]:
        """总结单个笔记"""
        filepath = Path(note_path)

        # 如果是相对路径，尝试从 vault 根目录解析
        if not filepath.is_absolute():
            filepath = self.vault.vault_path / filepath

        if not filepath.exists():
            return {
                'status': 'error',
                'message': f'笔记不存在: {note_path}'
            }

        parser = MarkdownParser()

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        metadata = parser.parse_frontmatter(content)
        title = parser.extract_title(content)

        # 提取正文
        body = parser.extract_body(content)

        # 计算字数
        word_count = parser.count_words(content)

        # 提取关键信息
        sections = parser.extract_sections(content)

        summary_note = {
            'path': str(filepath),
            'relative_path': str(filepath.relative_to(self.vault.vault_path)),
            'title': title,
            'content': body,
            'word_count': word_count,
            'created': metadata.get('created', ''),
            'tags': metadata.get('tags', []),
            'sections': list(sections.keys()),
            'reading_time': parser.get_reading_time(content)
        }

        return {
            'status': 'success',
            'note': summary_note
        }

    def _summarize_inbox(self, max_length: int) -> Dict[str, Any]:
        """总结 Inbox 所有笔记"""
        inbox_notes = self.vault.get_inbox_notes()

        if not inbox_notes:
            return {
                'status': 'success',
                'count': 0,
                'notes': []
            }

        parser = MarkdownParser()
        notes = []

        for note_file in inbox_notes:
            try:
                with open(note_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                metadata = parser.parse_frontmatter(content)
                title = parser.extract_title(content)
                body = parser.extract_body(content)

                word_count = parser.count_words(content)

                # 生成摘要（取前 max_length 字符）
                summary = body[:max_length]
                if len(body) > max_length:
                    summary += "..."

                notes.append({
                    'path': str(note_file),
                    'relative_path': str(note_file.relative_to(self.vault.vault_path)),
                    'title': title,
                    'content': summary,
                    'word_count': word_count,
                    'created': metadata.get('created', ''),
                    'tags': metadata.get('tags', []),
                    'reading_time': parser.get_reading_time(content)
                })
            except Exception as e:
                continue

        return {
            'status': 'success',
            'count': len(notes),
            'notes': notes
        }

    def _summarize_directory(self, dir_path: str, max_length: int) -> Dict[str, Any]:
        """总结指定目录"""
        directory = Path(dir_path)

        # 如果是相对路径，尝试从 vault 根目录解析
        if not directory.is_absolute():
            directory = self.vault.vault_path / directory

        if not directory.exists():
            return {
                'status': 'error',
                'message': f'目录不存在: {dir_path}'
            }

        parser = MarkdownParser()
        notes = []

        for note_file in directory.rglob("*.md"):
            try:
                with open(note_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                metadata = parser.parse_frontmatter(content)
                title = parser.extract_title(content)
                body = parser.extract_body(content)

                word_count = parser.count_words(content)

                # 生成摘要
                summary = body[:max_length]
                if len(body) > max_length:
                    summary += "..."

                notes.append({
                    'path': str(note_file),
                    'relative_path': str(note_file.relative_to(self.vault.vault_path)),
                    'title': title,
                    'content': summary,
                    'word_count': word_count,
                    'created': metadata.get('created', ''),
                    'tags': metadata.get('tags', []),
                    'reading_time': parser.get_reading_time(content)
                })
            except Exception:
                continue

        return {
            'status': 'success',
            'count': len(notes),
            'directory': str(directory),
            'notes': notes
        }

    def generate_ai_summary(self, content: str, max_sentences: int = 3) -> str:
        """生成 AI 风格的摘要（简单实现）"""
        sentences = re.split(r'[。！？\n]', content)

        # 过滤空句子
        sentences = [s.strip() for s in sentences if s.strip()]

        # 取前 max_sentences 句
        summary_sentences = sentences[:max_sentences]

        return '。'.join(summary_sentences) + ('。' if summary_sentences else '')

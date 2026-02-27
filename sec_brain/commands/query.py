"""
Query Command - Answer questions based on note library
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import re

from .base import BaseCommand
from ..core.parser import MarkdownParser
from ..core.vault import VaultManager
from ..ui.formatter import OutputFormatter


class QueryCommand:
    """问答命令类"""

    def __init__(self, vault_path: Optional[Path] = None):
        self.vault = VaultManager(vault_path)
        self.formatter = OutputFormatter()
        self.search_dirs = [
            self.vault.projects_path,
            self.vault.areas_path,
            self.vault.resources_path,
            self.vault.daily_path
        ]

    def execute(self, **kwargs) -> Dict[str, Any]:
        question = kwargs.get('question')
        if not question:
            return {'status': 'error', 'message': 'Must specify question'}
        return self.answer_question(question)

    def format_result(self, result: Dict[str, Any], output_format: str = "text") -> str:
        if output_format == "json":
            import json
            return json.dumps(result, ensure_ascii=False, indent=2)
        if result['status'] == 'error':
            return "Error: " + result.get('message', 'Unknown')
        return self.format_answer_text(result)

    def run(self, **kwargs) -> str:
        output_format = kwargs.pop('output_format', 'text')
        result = self.execute(**kwargs)
        return self.format_result(result, output_format)

    def answer_question(self, question: str) -> Dict[str, Any]:
        keywords = self.extract_keywords(question)
        all_notes = []
        for keyword in keywords:
            notes = self.search_notes_by_keyword(keyword)
            all_notes.extend(notes)

        seen = set()
        unique_notes = []
        for note in all_notes:
            key = str(note['path'])
            if key not in seen:
                seen.add(key)
                unique_notes.append(note)

        return {
            'status': 'success',
            'question': question,
            'keywords': keywords,
            'notes': unique_notes
        }

    def extract_keywords(self, question: str) -> List[str]:
        keywords = []
        question_lower = question.lower()

        if '什么' in question_lower or '如何' in question_lower or '怎么' in question:
            cn_keywords = re.findall(r'[\u4e00-\u9fff]+', question)
            keywords = cn_keywords[1:] if cn_keywords else []
        else:
            cn_keywords = re.findall(r'[\u4e00-\u9fff]+', question)
            keywords = cn_keywords

        en_keywords = re.findall(r'\b[a-zA-Z]{3,}\b', question)
        keywords.extend(en_keywords)

        if not keywords:
            keywords = [question]

        return list(set(keywords))

    def search_notes_by_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        results = []
        keyword_lower = keyword.lower()

        for search_dir in self.search_dirs:
            if not search_dir.exists():
                continue

            for md_file in search_dir.rglob("*.md"):
                try:
                    with open(md_file, 'r', encoding='utf-8') as f:
                        content = f.read()

                    if keyword_lower in content.lower():
                        parser = MarkdownParser()
                        metadata = parser.parse_frontmatter(content)
                        title = parser.extract_title(content)
                        body = parser.extract_body(content)

                        results.append({
                            'path': md_file,
                            'relative_path': str(md_file.relative_to(self.vault.vault_path)),
                            'title': title,
                            'content': body,
                            'metadata': metadata
                        })
                except Exception:
                    continue

        return results

    def format_answer_text(self, result: Dict[str, Any]) -> str:
        question = result.get('question', '')
        keywords = result.get('keywords', [])
        notes = result.get('notes', [])

        output = ["=" * 80]
        output.append("Question: " + question)
        output.append("=" * 80)
        output.append("")

        if not notes:
            output.append("No relevant information found")
            return "\n".join(output)

        output.append("Found relevant information:")
        output.append("")

        for i, note in enumerate(notes[:5], 1):
            title = note.get('title', 'No title')
            path = note.get('relative_path', '')
            content = note.get('content', '')

            output.append(str(i) + ". " + title)
            output.append("   Path: " + path)

            content_lines = content.split('\n')
            relevant_lines = []
            for keyword in keywords:
                for line in content_lines:
                    if keyword.lower() in line.lower() and line.strip():
                        relevant_lines.append("   - " + line.strip())

            if relevant_lines:
                for line in relevant_lines[:3]:
                    output.append(line)
            else:
                summary = content[:100]
                output.append("   " + summary + "...")

            output.append("")

        if len(notes) > 5:
            output.append("... and " + str(len(notes) - 5) + " more notes")

        return "\n".join(output)

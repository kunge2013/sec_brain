"""
Search Command - Search notes by keyword
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import re

from .base import BaseCommand
from ..core.parser import MarkdownParser


class SearchCommand(BaseCommand):
    """搜索命令类"""

    def __init__(self, vault_path: Optional[Path] = None):
        super().__init__(vault_path)
        self.search_dirs = [
            self.vault.projects_path,
            self.vault.areas_path,
            self.vault.resources_path,
            self.vault.daily_path
        ]

    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行搜索命令"""
        keyword = kwargs.get('keyword')
        limit = kwargs.get('limit', 10)
        tag = kwargs.get('tag')

        if not keyword and not tag:
            return {
                'status': 'error',
                'message': '必须指定 --keyword 或 --tag'
            }

        if tag:
            return self._search_by_tag(tag, limit)
        else:
            return self._search_by_keyword(keyword, limit)

    def format_result(self, result: Dict[str, Any], output_format: str = "text") -> str:
        """格式化结果"""
        if output_format == "json":
            import json
            return json.dumps(result, ensure_ascii=False, indent=2)

        if result['status'] == 'error':
            return f"✗ 错误: {result.get('message', 'Unknown error')}"

        if 'results' in result:
            return self._format_search_results(
                result['results'],
                result.get('keyword', ''),
                result.get('tag', '')
            )

        return str(result)

    def _search_by_keyword(self, keyword: str, limit: int) -> Dict[str, Any]:
        """按关键词搜索笔记"""
        results = []
        keyword_lower = keyword.lower()

        for search_dir in self.search_dirs:
            if not search_dir.exists():
                continue

            for md_file in search_dir.rglob("*.md"):
                try:
                    with open(md_file, 'r', encoding='utf-8') as f:
                        content = f.read()

                    parser = MarkdownParser()
                    metadata = parser.parse_frontmatter(content)
                    score = self._calculate_match_score(content, keyword_lower, metadata)

                    if score > 0:
                        results.append({
                            'score': score,
                            'path': md_file,
                            'relative_path': str(md_file.relative_to(self.vault.vault_path)),
                            'title': parser.extract_title(content),
                            'metadata': metadata,
                            'content': content
                        })
                except Exception:
                    continue

        # 按分数降序排序
        results.sort(key=lambda x: x['score'], reverse=True)

        return {
            'status': 'success',
            'keyword': keyword,
            'count': len(results),
            'results': results[:limit]
        }

    def _search_by_tag(self, tag: str, limit: int) -> Dict[str, Any]:
        """按标签搜索笔记"""
        results = []
        tag_lower = tag.lower()

        for search_dir in self.search_dirs:
            if not search_dir.exists():
                continue

            for md_file in search_dir.rglob("*.md"):
                try:
                    with open(md_file, 'r', encoding='utf-8') as f:
                        content = f.read()

                    parser = MarkdownParser()
                    metadata = parser.parse_frontmatter(content)
                    tags = metadata.get('tags', [])

                    tag_str = ' '.join(tags) if isinstance(tags, list) else tags

                    if tag_lower in tag_str.lower():
                        results.append({
                            'score': 1.0,
                            'path': md_file,
                            'relative_path': str(md_file.relative_to(self.vault.vault_path)),
                            'title': parser.extract_title(content),
                            'metadata': metadata,
                            'content': content
                        })
                except Exception:
                    continue

        return {
            'status': 'success',
            'tag': tag,
            'count': len(results),
            'results': results[:limit]
        }

    def _calculate_match_score(self, content: str, keyword: str, metadata: Dict[str, Any]) -> float:
        """计算匹配分数"""
        score = 0.0

        # 标题匹配（权重最高）
        title_match = re.search(r'^#\s+(.+)', content, re.MULTILINE)
        if title_match:
            title = title_match.group(1).lower()
            if keyword in title:
                score += 50.0
                if keyword == title:
                    score += 30.0

        # 标签匹配
        tags = metadata.get('tags', [])
        tags_str = ' '.join(tags) if isinstance(tags, list) else str(tags)
        if keyword in tags_str.lower():
            score += 30.0

        # 内容匹配
        count = content.lower().count(keyword)
        score += count * 5.0

        return score

    def _format_search_results(self, results: List[Dict[str, Any]], keyword: str, tag: str) -> str:
        """格式化搜索结果"""
        if not results:
            return f"未找到匹配的笔记"

        search_term = tag if tag else keyword

        output = [f"找到 {len(results)} 条相关笔记: '{search_term}'"]
        output.append("=" * 80)
        output.append("")

        for i, result in enumerate(results, 1):
            title = result['title']
            path = result['relative_path']
            score = result['score']
            metadata = result['metadata']

            # 提取摘要
            content = result['content']
            body_start = content.find("---", 3)
            if body_start != -1:
                body = content[body_start + 3:].strip()
                body = re.sub(r'^#\s+.+', '', body, count=1).strip()
                summary = body[:150] + "..." if len(body) > 150 else body
            else:
                summary = content[:150] + "..." if len(content) > 150 else content

            tags = metadata.get('tags', [])
            created = metadata.get('created', '未知')

            output.append(f"{i}. {title}")
            output.append(f"   📁 {path}")
            output.append(f"   ⭐ 匹配度: {score:.0f}")
            if tags:
                output.append(f"   🏷️  {', '.join(tags) if isinstance(tags, list) else tags}")
            output.append(f"   📅 {created}")
            output.append(f"   📄 {summary}")
            output.append("")

        return "\n".join(output)

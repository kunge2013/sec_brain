"""
Link Command - Manage note links and wikilinks
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import re

from .base import BaseCommand
from ..core.parser import MarkdownParser


class LinkCommand(BaseCommand):
    """关联链接命令类"""

    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行链接命令"""
        action = kwargs.get('action', 'create')

        if action == 'create':
            return self._create_link(
                kwargs.get('source'),
                kwargs.get('target'),
                kwargs.get('bidirectional', False),
                dry_run=kwargs.get('dry_run', False)
            )
        elif action == 'suggest':
            return self._suggest_links(
                kwargs.get('note'),
                limit=kwargs.get('limit', 5)
            )
        elif action == 'auto':
            inbox = kwargs.get('inbox', False)
            directory = kwargs.get('dir')
            return self._auto_link(
                kwargs.get('note'),
                inbox=inbox,
                directory=directory,
                dry_run=kwargs.get('dry_run', False)
            )
        elif action == 'list':
            return self._list_links(kwargs.get('note'))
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

        if result['status'] == 'success':
            lines = ["✓ 链接操作成功"]
            if 'message' in result:
                lines.append(f"  {result['message']}")
            if 'links_created' in result:
                lines.append(f"  创建链接: {result['links_created']}")
            if 'source' in result and 'target' in result:
                lines.append(f"  {result['source']} → {result['target']}")
            return "\n".join(lines)

        elif result['status'] == 'error':
            return f"✗ 错误: {result.get('message', 'Unknown error')}"

        elif result['status'] == 'dry_run':
            lines = ["[Dry Run] 预览操作:"]
            if 'message' in result:
                lines.append(f"  {result['message']}")
            return "\n".join(lines)

        # 格式化建议
        if 'suggestions' in result:
            return self.formatter.format_link_suggestions(
                result.get('note_path', ''),
                result['suggestions']
            )

        # 格式化链接列表
        if 'links' in result:
            return self.formatter.format_links(result['links'])

        return str(result)

    def _create_link(
        self,
        source: Optional[str],
        target: Optional[str],
        bidirectional: bool,
        dry_run: bool = False
    ) -> Dict[str, Any]:
        """创建 wikilink"""
        if not source or not target:
            return {
                'status': 'error',
                'message': '必须指定 source 和 target'
            }

        source_path = Path(source)
        target_path = Path(target)

        # 如果是相对路径，从 vault 根目录解析
        if not source_path.is_absolute():
            source_path = self.vault.vault_path / source
        if not target_path.is_absolute():
            target_path = self.vault.vault_path / target

        if not source_path.exists():
            return {
                'status': 'error',
                'message': f'源文件不存在: {source}'
            }

        if not target_path.exists():
            return {
                'status': 'error',
                'message': f'目标文件不存在: {target}'
            }

        if dry_run:
            return {
                'status': 'dry_run',
                'message': f'将在 {source} 中添加链接到 {target}',
                'source': str(source_path),
                'target': str(target_path),
                'bidirectional': bidirectional
            }

        # 读取源文件
        with open(source_path, 'r', encoding='utf-8') as f:
            content = f.read()

        parser = MarkdownParser()

        # 检查链接是否已存在
        existing_links = parser.extract_wikilinks(content)
        target_name = target_path.stem

        if target_name in existing_links:
            return {
                'status': 'success',
                'message': '链接已存在',
                'source': str(source_path),
                'target': str(target_path),
                'links_created': 0
            }

        # 添加链接到 Related Links 章节
        if '## Related Links' in content or '## 相关链接' in content:
            # 找到 Related Links 章节
            lines = content.split('\n')
            insert_pos = -1

            for i, line in enumerate(lines):
                if line.strip() in ['## Related Links', '## 相关链接']:
                    insert_pos = i + 1
                    # 找到列表结束位置
                    for j in range(i + 1, min(i + 20, len(lines))):
                        if lines[j].strip() and not lines[j].strip().startswith('-'):
                            insert_pos = j
                            break
                    break

            if insert_pos > 0:
                lines.insert(insert_pos, f"- [[{target_name}]]")
                content = '\n'.join(lines)
            else:
                # 添加到文件末尾
                content += f"\n\n## Related Links\n\n- [[{target_name}]]"
        else:
            # 添加 Related Links 章节到文件末尾
            content += f"\n\n## Related Links\n\n- [[{target_name}]]"

        # 写入源文件
        with open(source_path, 'w', encoding='utf-8') as f:
            f.write(content)

        links_created = 1

        # 双向链接
        if bidirectional:
            with open(target_path, 'r', encoding='utf-8') as f:
                target_content = f.read()

            source_name = source_path.stem
            existing_target_links = parser.extract_wikilinks(target_content)

            if source_name not in existing_target_links:
                if '## Related Links' in target_content or '## 相关链接' in target_content:
                    lines = target_content.split('\n')
                    insert_pos = -1

                    for i, line in enumerate(lines):
                        if line.strip() in ['## Related Links', '## 相关链接']:
                            insert_pos = i + 1
                            for j in range(i + 1, min(i + 20, len(lines))):
                                if lines[j].strip() and not lines[j].strip().startswith('-'):
                                    insert_pos = j
                                    break
                            break

                    if insert_pos > 0:
                        lines.insert(insert_pos, f"- [[{source_name}]]")
                        target_content = '\n'.join(lines)
                    else:
                        target_content += f"\n\n## Related Links\n\n- [[{source_name}]]"
                else:
                    target_content += f"\n\n## Related Links\n\n- [[{source_name}]]"

                with open(target_path, 'w', encoding='utf-8') as f:
                    f.write(target_content)

                links_created = 2

        return {
            'status': 'success',
            'source': str(source_path),
            'target': str(target_path),
            'bidirectional': bidirectional,
            'links_created': links_created
        }

    def _suggest_links(self, note_path: Optional[str], limit: int) -> Dict[str, Any]:
        """建议关联笔记"""
        if not note_path:
            return {
                'status': 'error',
                'message': '必须指定 --note'
            }

        note_file = Path(note_path)
        if not note_file.is_absolute():
            note_file = self.vault.vault_path / note_path

        if not note_file.exists():
            return {
                'status': 'error',
                'message': f'笔记不存在: {note_path}'
            }

        # 读取源笔记
        with open(note_file, 'r', encoding='utf-8') as f:
            source_content = f.read()

        parser = MarkdownParser()
        source_metadata = parser.parse_frontmatter(source_content)
        source_tags = source_metadata.get('tags', [])
        source_title = parser.extract_title(source_content)

        # 提取关键词
        keywords = set()
        if isinstance(source_tags, str):
            keywords.update(tag.strip() for tag in source_tags.split(','))
        elif isinstance(source_tags, list):
            keywords.update(source_tags)

        # 从标题提取关键词（分割中文和英文）
        title_words = re.findall(r'[\u4e00-\u9fff]+|[a-zA-Z]+', source_title)
        keywords.update(word for word in title_words if len(word) > 1)

        # 搜索相关笔记
        all_notes = self.vault.get_all_notes(include_inbox=False)
        suggestions = []

        for candidate_note in all_notes:
            if candidate_note == note_file:
                continue

            try:
                with open(candidate_note, 'r', encoding='utf-8') as f:
                    candidate_content = f.read()

                candidate_metadata = parser.parse_frontmatter(candidate_content)
                candidate_tags = candidate_metadata.get('tags', [])
                candidate_title = parser.extract_title(candidate_content)

                # 计算相关度
                relevance = 0.0
                reasons = []

                # 标签匹配
                if isinstance(candidate_tags, str):
                    candidate_tag_list = [tag.strip() for tag in candidate_tags.split(',')]
                elif isinstance(candidate_tags, list):
                    candidate_tag_list = candidate_tags
                else:
                    candidate_tag_list = []

                common_tags = set(keywords) & set(candidate_tag_list)
                if common_tags:
                    relevance += len(common_tags) * 0.5
                    reasons.append(f"共享标签: {', '.join(common_tags)}")

                # 标题匹配
                for keyword in keywords:
                    if keyword.lower() in candidate_title.lower():
                        relevance += 0.3
                        reasons.append(f"标题包含 '{keyword}'")

                # 内容匹配
                content_lower = candidate_content.lower()
                for keyword in keywords:
                    if keyword.lower() in content_lower:
                        relevance += 0.1

                # 同一目录
                if candidate_note.parent == note_file.parent:
                    relevance += 0.2
                    reasons.append("同一目录")

                if relevance > 0.3:
                    suggestions.append({
                        'path': str(candidate_note),
                        'relative_path': str(candidate_note.relative_to(self.vault.vault_path)),
                        'title': candidate_title,
                        'relevance': min(relevance, 1.0),
                        'reason': '; '.join(reasons)
                    })
            except Exception:
                continue

        # 按相关度排序
        suggestions.sort(key=lambda x: x['relevance'], reverse=True)

        return {
            'status': 'success',
            'note_path': str(note_file),
            'suggestions': suggestions[:limit]
        }

    def _auto_link(
        self,
        note_path: Optional[str],
        inbox: bool,
        directory: Optional[str],
        dry_run: bool
    ) -> Dict[str, Any]:
        """自动建立关联"""
        targets = []

        if note_path:
            targets = [Path(note_path)]
        elif inbox:
            targets = self.vault.get_inbox_notes()
        elif directory:
            dir_path = Path(directory)
            if not dir_path.is_absolute():
                dir_path = self.vault.vault_path / directory
            targets = list(dir_path.rglob("*.md"))
        else:
            return {
                'status': 'error',
                'message': '请指定 --note, --inbox, 或 --dir'
            }

        results = []

        for target_file in targets:
            if not target_file.exists():
                continue

            # 建议链接
            suggest_result = self._suggest_links(str(target_file), limit=3)

            if suggest_result['status'] == 'success':
                for suggestion in suggest_result['suggestions']:
                    if suggestion['relevance'] > 0.5:
                        if not dry_run:
                            self._create_link(
                                str(target_file),
                                suggestion['path'],
                                bidirectional=False
                            )

                        results.append({
                            'source': str(target_file),
                            'target': suggestion['path'],
                            'relevance': suggestion['relevance']
                        })

        return {
            'status': 'success',
            'dry_run': dry_run,
            'processed': len(targets),
            'links_created': len(results),
            'results': results
        }

    def _list_links(self, note_path: Optional[str]) -> Dict[str, Any]:
        """列出笔记中的链接"""
        if not note_path:
            # 扫描所有笔记的链接
            all_links = []

            for note_file in self.vault.get_all_notes(include_inbox=False):
                try:
                    with open(note_file, 'r', encoding='utf-8') as f:
                        content = f.read()

                    parser = MarkdownParser()
                    wikilinks = parser.extract_wikilinks(content)

                    for link in wikilinks:
                        all_links.append({
                            'source': str(note_file.relative_to(self.vault.vault_path)),
                            'target': link,
                            'bidirectional': False
                        })
                except Exception:
                    continue

            return {
                'status': 'success',
                'count': len(all_links),
                'links': all_links
            }

        # 列出单个笔记的链接
        note_file = Path(note_path)
        if not note_file.is_absolute():
            note_file = self.vault.vault_path / note_path

        if not note_file.exists():
            return {
                'status': 'error',
                'message': f'笔记不存在: {note_path}'
            }

        with open(note_file, 'r', encoding='utf-8') as f:
            content = f.read()

        parser = MarkdownParser()
        wikilinks = parser.extract_wikilinks(content)

        links = [{
            'source': str(note_file.relative_to(self.vault.vault_path)),
            'target': link,
            'bidirectional': False
        } for link in wikilinks]

        return {
            'status': 'success',
            'count': len(links),
            'links': links
        }

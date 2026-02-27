"""
Organize Command - Organize Inbox notes into PARA structure
"""

import shutil
from pathlib import Path
from typing import Dict, Any, List, Optional
import re

from .base import BaseCommand
from ..core.parser import MarkdownParser


class OrganizeCommand(BaseCommand):
    """整理 Inbox 命令类"""

    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行整理命令"""
        dry_run = kwargs.get('dry_run', True)
        auto_link = kwargs.get('auto_link', False)
        confirm = kwargs.get('confirm', False)

        if confirm:
            dry_run = False

        # 分析 Inbox
        notes = self._analyze_inbox()

        if not notes:
            return {
                'status': 'empty',
                'message': 'Inbox 中没有笔记需要整理'
            }

        # 创建整理计划
        plan = self._create_plan(notes)

        if dry_run:
            return {
                'status': 'plan',
                'dry_run': True,
                'message': '整理计划（预览模式）',
                'notes': plan,
                'count': len(plan)
            }

        # 执行整理
        return self._execute_plan(plan, auto_link=auto_link)

    def format_result(self, result: Dict[str, Any], output_format: str = "text") -> str:
        """格式化结果"""
        if output_format == "json":
            import json
            return json.dumps(result, ensure_ascii=False, indent=2)

        if result['status'] == 'empty':
            return f"Inbox 中没有笔记需要整理"

        if result['status'] == 'plan':
            return self.formatter.format_organize_plan(result)

        if result['status'] == 'error':
            return f"✗ 错误: {result.get('message', 'Unknown error')}"

        if result['status'] == 'success':
            lines = ["✓ 整理完成"]
            lines.append(f"  整理笔记: {result.get('moved', 0)}")
            lines.append(f"  创建链接: {result.get('linked', 0)}")
            lines.append(f"  失败: {result.get('failed', 0)}")
            return "\n".join(lines)

        return str(result)

    def _analyze_inbox(self) -> List[Dict[str, Any]]:
        """分析 Inbox 笔记"""
        inbox_notes = self.vault.get_inbox_notes()

        if not inbox_notes:
            return []

        parser = MarkdownParser()
        notes = []

        for note_file in inbox_notes:
            try:
                with open(note_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                metadata = parser.parse_frontmatter(content)
                tags = metadata.get('tags', [])

                if isinstance(tags, str):
                    tag_list = [tag.strip() for tag in tags.split(',')]
                else:
                    tag_list = tags

                title = parser.extract_title(content)

                notes.append({
                    'file': note_file,
                    'name': note_file.name,
                    'title': title,
                    'content': content,
                    'tags': tag_list,
                    'metadata': metadata
                })
            except Exception:
                continue

        return notes

    def _analyze_note_classification(self, content: str, tags: List[str], title: str) -> Dict[str, Any]:
        """分析笔记并推荐分类"""
        content_lower = content.lower()
        tags_lower = [tag.lower() for tag in tags]
        title_lower = title.lower()

        # 分析关键词
        keywords = {
            'project': ['项目', 'project', '任务', 'task', '里程碑', 'milestone', '目标', 'goal'],
            'area': ['学习', 'learn', '领域', 'area', '研究', 'research', '知识', 'knowledge'],
            'resource': ['文章', 'article', '书籍', 'book', '视频', 'video', '资源', 'resource', '参考', 'reference'],
            'meeting': ['会议', 'meeting', '讨论', 'discussion', '记录', 'record'],
            'daily': ['日记', 'journal', '感想', 'thought', '想法', 'idea'],
            'book': ['读书笔记', 'book note', '书评', 'review'],
            'article': ['阅读笔记', 'reading note', '论文', 'paper']
        }

        scores = {}
        for category, words in keywords.items():
            score = 0
            for word in words:
                if word in content_lower:
                    score += 1
                if word in title_lower:
                    score += 2
                if word in tags_lower:
                    score += 3
            scores[category] = score

        # 决定目标目录
        target_dir = "02_Areas"  # 默认
        subdirectory = "通用"
        reason = "默认分类到领域知识"

        # 项目分类
        if scores['project'] >= 2:
            target_dir = "01_Projects"
            subdirectory = self._extract_project_name(title, content, tags)
            reason = "内容包含项目相关关键词"

        # 会议记录
        elif scores['meeting'] > 0:
            target_dir = "01_Projects"
            subdirectory = self._extract_project_name(title, content, tags, default="会议记录")
            reason = "会议记录，关联到项目"

        # 日常笔记
        elif scores['daily'] > 0:
            target_dir = "Daily"
            subdirectory = ""
            reason = "日常感想或日记"

        # 读书笔记
        elif scores['book'] > 0 or 'book' in tags_lower or '书籍' in tags_lower:
            target_dir = "03_Resources"
            subdirectory = "Books"
            reason = "读书笔记"

        # 阅读笔记
        elif scores['article'] > 0 or 'article' in tags_lower or '文章' in tags_lower:
            target_dir = "03_Resources"
            subdirectory = "Articles"
            reason = "阅读笔记"

        # 资源分类
        elif scores['resource'] > 0:
            target_dir = "03_Resources"
            subdirectory = self._determine_resource_subdirectory(content, tags, title)
            reason = "属于参考资源"

        # 领域分类
        elif scores['area'] > 0:
            target_dir = "02_Areas"
            subdirectory = self._determine_area_subdirectory(content, tags, title)
            reason = "属于领域知识"

        # 根据标签推荐子目录
        if target_dir == "02_Areas" and subdirectory == "通用":
            tag_based_subdir = self._get_subdirectory_from_tags(tags)
            if tag_based_subdir:
                subdirectory = tag_based_subdir
                reason = f"根据标签 '{tags[0]}' 推荐分类"

        target_path = self.vault.vault_path / target_dir
        if subdirectory:
            target_path = target_path / subdirectory

        return {
            'target_dir': str(target_dir),
            'subdirectory': subdirectory,
            'target_path': str(target_path),
            'reason': reason,
            'scores': scores
        }

    def _extract_project_name(self, title: str, content: str, tags: List[str], default: str = "通用项目") -> str:
        """从内容中提取项目名称"""
        # 从标签中查找
        for tag in tags:
            if 'project' not in tag.lower() and len(tag) < 20:
                return tag

        # 从标题中提取
        # 查找冒号后的内容
        if ':' in title:
            return title.split(':', 1)[1].strip()

        return default

    def _determine_resource_subdirectory(self, content: str, tags: List[str], title: str) -> str:
        """确定资源子目录"""
        content_lower = content.lower()
        tags_lower = [tag.lower() for tag in tags]

        subdirs = {
            'Books': ['书', 'book', '阅读', 'read'],
            'Articles': ['文章', 'article', '论文', 'paper', 'blog'],
            'Videos': ['视频', 'video', '课程', 'course', '教程', 'tutorial'],
            'Tools': ['工具', 'tool', '软件', 'software', 'app'],
            'People': ['人物', 'person', '作者', 'author'],
            'Websites': ['网站', 'website', '链接', 'link', 'url']
        }

        for subdir, keywords in subdirs.items():
            for keyword in keywords:
                if keyword in content_lower or keyword in title_lower or keyword in tags_lower:
                    return subdir

        return "Articles"  # 默认

    def _determine_area_subdirectory(self, content: str, tags: List[str], title: str) -> str:
        """确定领域子目录"""
        content_lower = content.lower()
        tags_lower = [tag.lower() for tag in tags]

        # 编程相关
        programming_keywords = [
            'python', 'javascript', 'java', 'go', 'rust', 'c++', 'ruby',
            '编程', '代码', 'code', 'development', 'frontend', 'backend',
            'web', 'api', 'database', '算法', 'algorithm'
        ]

        for keyword in programming_keywords:
            if keyword in content_lower or keyword in title_lower or keyword in tags_lower:
                if 'frontend' in content_lower or 'web' in title_lower:
                    return "前端开发"
                elif 'backend' in content_lower or 'database' in content_lower:
                    return "后端开发"
                elif 'python' in tags_lower or 'python' in content_lower:
                    return "编程/Python"
                else:
                    return "编程"

        # 学习相关
        if '学习' in content_lower or 'learn' in content_lower:
            for topic in ['英语', 'math', '数学', '历史', 'history']:
                if topic in content_lower or topic in tags_lower:
                    return f"学习/{topic}"
            return "学习"

        return "通用"

    def _get_subdirectory_from_tags(self, tags: List[str]) -> Optional[str]:
        """从标签获取子目录"""
        if not tags:
            return None

        # 直接使用第一个标签作为子目录
        first_tag = tags[0]

        # 过滤掉过长的标签或特殊标签
        if len(first_tag) > 20 or first_tag.lower() in ['note', 'untitled', 'general']:
            return None

        return first_tag

    def _create_plan(self, notes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """创建整理计划"""
        plan = []

        for note in notes:
            analysis = self._analyze_note_classification(
                note['content'],
                note['tags'],
                note['title']
            )

            plan.append({
                'source': str(note['file']),
                'name': note['name'],
                'title': note['title'],
                'target': analysis['target_path'],
                'target_dir': analysis['target_dir'],
                'subdirectory': analysis['subdirectory'],
                'reason': analysis['reason']
            })

        return plan

    def _execute_plan(self, plan: List[Dict[str, Any]], auto_link: bool = False) -> Dict[str, Any]:
        """执行整理计划"""
        moved = 0
        failed = 0
        linked = 0

        for item in plan:
            source_path = Path(item['source'])
            target_path = Path(item['target'])

            if not source_path.exists():
                failed += 1
                continue

            try:
                # 移动文件
                new_path = self.vault.move_note(source_path, target_path)

                if new_path:
                    moved += 1

                    # 更新 plan 中的目标路径
                    item['actual_target'] = str(new_path)
                else:
                    failed += 1
            except Exception as e:
                failed += 1
                continue

        # 自动创建链接
        if auto_link:
            from .link import LinkCommand
            link_cmd = LinkCommand(self.vault.vault_path)

            for item in plan:
                if 'actual_target' not in item:
                    continue

                # 建议链接
                suggest_result = link_cmd._suggest_links(str(item['actual_target']), limit=3)

                if suggest_result['status'] == 'success':
                    for suggestion in suggest_result['suggestions']:
                        if suggestion['relevance'] > 0.6:
                            link_cmd._create_link(
                                str(item['actual_target']),
                                suggestion['path'],
                                bidirectional=False
                            )
                            linked += 1

        return {
            'status': 'success',
            'moved': moved,
            'failed': failed,
            'linked': linked,
            'plan': plan
        }

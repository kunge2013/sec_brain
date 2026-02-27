"""
Output Formatter - Format command output for display
"""

import json
from typing import Dict, List, Any, Optional
from datetime import datetime


class OutputFormatter:
    """输出格式化类"""

    def __init__(self, indent: int = 2, width: int = 80):
        self.indent = indent
        self.width = width

    # Result formatting

    def format_result(self, result: Dict[str, Any], output_format: str = "text") -> str:
        """格式化通用结果"""
        if output_format == "json":
            return json.dumps(result, ensure_ascii=False, indent=self.indent)

        return self.format_result_text(result)

    def format_result_text(self, result: Dict[str, Any]) -> str:
        """格式化为文本"""
        status = result.get("status", "unknown")

        if status == "success":
            lines = ["✓ Success"]
            if "filepath" in result:
                lines.append(f"  File: {result['filepath']}")
            if "title" in result:
                lines.append(f"  Title: {result['title']}")
            if "tags" in result and result['tags']:
                lines.append(f"  Tags: {', '.join(result['tags'])}")
            return "\n".join(lines)

        elif status == "error":
            return f"✗ Error: {result.get('message', 'Unknown error')}"

        elif status == "preview":
            lines = ["Preview (dry-run):"]
            if "title" in result:
                lines.append(f"  Title: {result['title']}")
            if "tags" in result and result['tags']:
                lines.append(f"  Tags: {', '.join(result['tags'])}")
            if "content_preview" in result:
                lines.append(f"  Content: {result['content_preview']}")
            return "\n".join(lines)

        return json.dumps(result, ensure_ascii=False)

    # Note list formatting

    def format_note_list(self, notes: List[Dict[str, Any]], max_length: int = 150) -> str:
        """格式化笔记列表"""
        if not notes:
            return "没有找到笔记"

        output = [f"找到 {len(notes)} 条笔记"]
        output.append("=" * self.width)
        output.append("")

        for i, note in enumerate(notes[:20], 1):
            title = note.get('title', '无标题')
            path = note.get('relative_path', note.get('path', ''))
            tags = note.get('tags', [])
            note_type = note.get('type', 'note')

            output.append(f"{i}. {title} [{note_type}]")
            output.append(f"   📁 {path}")
            if tags:
                output.append(f"   🏷️  {', '.join(tags)}")
            output.append("")

        if len(notes) > 20:
            output.append(f"... 还有 {len(notes) - 20} 条笔记未显示")

        return "\n".join(output)

    # Summary formatting

    def format_summary(self, note: Dict[str, Any], max_length: int = 200) -> str:
        """格式化笔记摘要"""
        title = note.get('title', '无标题')
        content = note.get('content', '')
        word_count = note.get('word_count', 0)

        output = [f"摘要: {title}"]
        output.append("-" * self.width)
        output.append("")

        if content:
            summary = content[:max_length]
            if len(content) > max_length:
                summary += "..."
            output.append(summary)
            output.append("")

        if word_count > 0:
            output.append(f"字数: {word_count}")

        return "\n".join(output)

    def format_summary_batch(self, summaries: List[Dict[str, Any]]) -> str:
        """批量格式化摘要"""
        output = [f"笔记摘要 ({len(summaries)} 篇)"]
        output.append("=" * self.width)
        output.append("")

        for i, summary in enumerate(summaries, 1):
            title = summary.get('title', '无标题')
            word_count = summary.get('word_count', 0)
            created = summary.get('created', '')

            output.append(f"{i}. {title}")
            if created:
                output.append(f"   创建: {created}")
            if word_count > 0:
                output.append(f"   字数: {word_count}")
            output.append("")

        return "\n".join(output)

    # Link formatting

    def format_links(self, links: List[Dict[str, Any]]) -> str:
        """格式化链接列表"""
        if not links:
            return "没有找到链接"

        output = [f"找到 {len(links)} 个链接"]
        output.append("=" * self.width)
        output.append("")

        for i, link in enumerate(links[:50], 1):
            source = link.get('source', '未知')
            target = link.get('target', '未知')
            bidirectional = link.get('bidirectional', False)

            icon = "↔️" if bidirectional else "→"
            output.append(f"{i}. {icon} {source} → {target}")

        if len(links) > 50:
            output.append(f"... 还有 {len(links) - 50} 个链接未显示")

        return "\n".join(output)

    def format_link_suggestions(self, note_path: str, suggestions: List[Dict[str, Any]]) -> str:
        """格式化链接建议"""
        output = [f"为 {note_path} 建议的关联"]
        output.append("=" * self.width)
        output.append("")

        if not suggestions:
            output.append("没有找到相关笔记，无法建议关联")
            return "\n".join(output)

        for i, suggestion in enumerate(suggestions[:10], 1):
            target = suggestion.get('path', suggestion.get('title', '未知'))
            relevance = suggestion.get('relevance', 0.0)
            reason = suggestion.get('reason', '未知原因')

            output.append(f"{i}. {target} (相关度: {relevance:.2f})")
            output.append(f"   理由: {reason}")
            output.append("")

        return "\n".join(output)

    # Project formatting

    def format_project_list(self, projects: List[Dict[str, Any]]) -> str:
        """格式化项目列表"""
        if not projects:
            return "没有找到项目"

        output = [f"项目列表 ({len(projects)} 个)"]
        output.append("=" * self.width)
        output.append("")

        for i, project in enumerate(projects, 1):
            name = project.get('name', '未知')
            status = project.get('status', 'unknown')
            area = project.get('area', '')
            path = project.get('relative_path', project.get('path', ''))
            tags = project.get('tags', [])

            # 状态图标
            status_icons = {
                'active': '🟢',
                'on_hold': '🟡',
                'completed': '✅',
                'archived': '📦',
                'unknown': '❓'
            }
            icon = status_icons.get(status, '❓')

            output.append(f"{i}. {icon} {name} [{status}]")
            if area:
                output.append(f"   所属领域: {area}")
            output.append(f"   📁 {path}")
            if tags:
                output.append(f"   🏷️  {', '.join(tags)}")
            output.append("")

        return "\n".join(output)

    # Organize formatting

    def format_organize_plan(self, plan: Dict[str, Any]) -> str:
        """格式化整理计划"""
        status = plan.get('status', 'unknown')

        if status == 'empty':
            return plan.get('message', 'Inbox 中没有笔记需要整理')

        notes = plan.get('notes', [])

        output = ["整理计划"]
        output.append("=" * self.width)
        output.append("")
        output.append(f"将整理 {len(notes)} 篇笔记:")
        output.append("")

        for i, note in enumerate(notes, 1):
            name = note.get('name', '未知')
            source = note.get('source', '')
            target = note.get('target', '')
            reason = note.get('reason', '')

            output.append(f"{i}. {name}")
            if source:
                output.append(f"   源: {source}")
            output.append(f"   目标: {target}")
            output.append(f"   理由: {reason}")
            output.append("")

        output.append("-" * self.width)
        output.append("提示: 使用 --confirm 参数执行整理")

        return "\n".join(output)

    # Utility methods

    def format_table(self, headers: List[str], rows: List[List[str]]) -> str:
        """格式化表格"""
        # 计算每列宽度
        col_widths = [len(h) for h in headers]

        for row in rows:
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    col_widths[i] = max(col_widths[i], len(str(cell)))

        # 添加列间距
        spacing = 2
        col_widths = [w + spacing for w in col_widths]

        # 格式化表头
        header_line = "|".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
        separator = "|".join("-" * col_widths[i] for i in range(len(headers)))

        output = [header_line, separator]

        # 格式化数据行
        for row in rows:
            cells = [str(row[i]) if i < len(row) else "" for i in range(len(headers))]
            row_line = "|".join(cell.ljust(col_widths[i]) for i, cell in enumerate(cells))
            output.append(row_line)

        return "\n".join(output)

    def format_dict(self, data: Dict[str, Any], prefix: str = "") -> str:
        """格式化字典"""
        lines = []

        for key, value in data.items():
            if isinstance(value, dict):
                lines.append(f"{prefix}{key}:")
                lines.extend(self.format_dict(value, prefix + "  ").split('\n'))
            elif isinstance(value, list):
                lines.append(f"{prefix}{key}:")
                for item in value:
                    if isinstance(item, dict):
                        lines.extend(self.format_dict(item, prefix + "  - ").split('\n'))
                    else:
                        lines.append(f"{prefix}  - {item}")
            else:
                lines.append(f"{prefix}{key}: {value}")

        return "\n".join(lines)

    def format_timestamp(self, timestamp: Optional[str]) -> str:
        """格式化时间戳"""
        if not timestamp:
            return "未知"

        try:
            # 尝试解析 ISO 格式
            dt = datetime.fromisoformat(timestamp.replace('kt', ' '))
            return dt.strftime("%Y-%m-%d %H:%M")
        except Exception:
            return timestamp

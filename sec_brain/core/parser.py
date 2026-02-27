"""
Markdown Parser - Parse and extract information from markdown files
"""

import re
from typing import Dict, List, Optional, Tuple


class MarkdownParser:
    """Markdown 解析器类"""

    def __init__(self):
        self.frontmatter_pattern = re.compile(r'^---\n(.*?)\n---', re.DOTALL)
        self.title_pattern = re.compile(r'^#\s+(.+)', re.MULTILINE)
        self.wikilink_pattern = re.compile(r'\[\[([^\]]+)\]\]')
        self.link_pattern = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')

    def parse_frontmatter(self, content: str) -> Dict[str, any]:
        """提取 YAML frontmatter"""
        if not content.startswith('---'):
            return {}

        match = self.frontmatter_pattern.search(content)
        if not match:
            return {}

        yaml_content = match.group(1)
        metadata = {}

        for line in yaml_content.split('\n'):
            line = line.strip()
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip()
                value = value.strip()

                # 处理数组
                if value.startswith('[') and value.endswith(']'):
                    array_content = value[1:-1].strip()
                    if array_content:
                        items = [item.strip() for item in array_content.split(',')]
                        metadata[key] = items
                    else:
                        metadata[key] = []
                else:
                    # 移除引号
                    if value.startswith('"') and value.endswith('"'):
                        value = value[1:-1]
                    elif value.startswith("'") and value.endswith("'"):
                        value = value[1:-1]
                    metadata[key] = value

        return metadata

    def extract_title(self, content: str) -> str:
        """提取标题"""
        # 先检查 frontmatter
        if content.startswith('---'):
            end = content.find('\n---', 3)
            if end != -1:
                body = content[end + 4:]
            else:
                body = content
        else:
            body = content

        # 查找第一个一级标题
        match = self.title_pattern.search(body)
        if match:
            return match.group(1).strip()

        # 如果没有标题，返回文件名或默认标题
        return "Untitled"

    def extract_body(self, content: str) -> str:
        """提取正文内容（去除 frontmatter 和标题）"""
        # 去除 frontmatter
        if content.startswith('---'):
            end = content.find('\n---', 3)
            if end != -1:
                body = content[end + 4:]
            else:
                body = content
        else:
            body = content

        # 去除标题
        body = self.title_pattern.sub('', body, count=1).strip()

        return body

    def extract_wikilinks(self, content: str) -> List[str]:
        """提取 wikilinks"""
        matches = self.wikilink_pattern.findall(content)
        return matches

    def extract_links(self, content: str) -> List[Tuple[str, str]]:
        """提取普通 markdown 链接，返回 (text, url) 元组列表"""
        matches = self.link_pattern.findall(content)
        return matches

    def extract_sections(self, content: str) -> Dict[str, str]:
        """提取所有章节内容"""
        sections = {}
        current_section = None
        current_lines = []

        lines = content.split('\n')

        for line in lines:
            # 检查是否是章节标题 (## or ###)
            section_match = re.match(r'^(#{2,3})\s+(.+)', line)
            if section_match:
                # 保存前一个章节
                if current_section:
                    sections[current_section] = '\n'.join(current_lines).strip()

                # 开始新章节
                current_section = section_match.group(2).strip()
                current_lines = []
            else:
                if current_section is not None:
                    current_lines.append(line)
                elif line.strip() and not line.strip().startswith('---'):
                    # 标题之前的内容
                    if 'body' not in sections:
                        sections['body'] = []
                    sections['body'].append(line)

        # 保存最后一个章节
        if current_section:
            sections[current_section] = '\n'.join(current_lines).strip()

        # 处理 body
        if 'body' in sections:
            sections = {k: v for k, v in sections.items() if k != 'body'}
            sections['_intro'] = '\n'.join(sections.get('body', [])).strip()

        return sections

    def extract_tags_from_frontmatter(self, content: str) -> List[str]:
        """从 frontmatter 提取标签"""
        metadata = self.parse_frontmatter(content)
        tags = metadata.get('tags', [])

        if isinstance(tags, str):
            # 如果是字符串，按逗号分割
            return [tag.strip() for tag in tags.split(',') if tag.strip()]
        elif isinstance(tags, list):
            return tags

        return []

    def extract_checklist_items(self, content: str, section: str = "任务") -> List[Dict[str, any]]:
        """提取检查列表项"""
        sections = self.extract_sections(content)

        if section not in sections:
            return []

        section_content = sections[section]
        items = []

        for line in section_content.split('\n'):
            # 匹配 - [ ] 或 - [x] 格式
            match = re.match(r'^-\s*\[([ x-])\]\s*(.+)', line)
            if match:
                checked = match.group(1) in ['x', 'X']
                text = match.group(2).strip()

                # 提取元数据 (priority, assignee, due_date)
                metadata_match = re.search(r'\(([^)]+)\)$', text)
                metadata = {}
                if metadata_match:
                    meta_str = metadata_match.group(1)
                    text = text[:metadata_match.start()].strip()

                    for meta_item in meta_str.split(','):
                        if ':' in meta_item:
                            key, value = meta_item.split(':', 1)
                            metadata[key.strip()] = value.strip()

                items.append({
                    'text': text,
                    'checked': checked,
                    'metadata': metadata
                })

        return items

    def count_words(self, content: str) -> int:
        """统计字数"""
        # 去除 frontmatter
        if content.startswith('---'):
            end = content.find('\n---', 3)
            if end != -1:
                content = content[end + 4:]

        # 计算中文字符
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', content))

        # 计算英文单词
        english_words = len(re.findall(r'\b[a-zA-Z]+\b', content))

        return chinese_chars + english_words

    def get_reading_time(self, content: str) -> int:
        """估算阅读时间（分钟）"""
        word_count = self.count_words(content)
        # 假设每分钟阅读 400 字
        return max(1, word_count // 400)

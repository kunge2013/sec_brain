"""
Vault Manager - Manages the PARA directory structure
"""

import os
import shutil
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict, Any

from .models import Note, Project, NoteMetadata, ProjectStatus, NoteType
from .parser import MarkdownParser


class VaultManager:
    """Vault 管理类"""

    PARA_DIRS = {
        'inbox': 'Inbox',
        'projects': '01_Projects',
        'areas': '02_Areas',
        'resources': '03_Resources',
        'archives': '04_Archives',
        'daily': 'Daily',
        'templates': 'Templates',
        'config': '_config'
    }

    RESOURCE_SUBDIRS = ['Books', 'Articles', 'Videos', 'Tools', 'People', 'Websites']

    def __init__(self, vault_path: Optional[Path] = None):
        # Convert to Path object if not already
        if vault_path is None:
            self.vault_path = Path("/root/workspace/knowage_mgr")
        elif isinstance(vault_path, str):
            self.vault_path = Path(vault_path)
        else:
            self.vault_path = vault_path

        self.inbox_path = self.vault_path / self.PARA_DIRS['inbox']
        self.projects_path = self.vault_path / self.PARA_DIRS['projects']
        self.areas_path = self.vault_path / self.PARA_DIRS['areas']
        self.resources_path = self.vault_path / self.PARA_DIRS['resources']
        self.archives_path = self.vault_path / self.PARA_DIRS['archives']
        self.daily_path = self.vault_path / self.PARA_DIRS['daily']
        self.templates_path = self.vault_path / self.PARA_DIRS['templates']
        self.config_path = self.vault_path / self.PARA_DIRS['config']

        self._ensure_directories()

    def _ensure_directories(self) -> None:
        """确保所有目录存在"""
        directories = [
            self.inbox_path,
            self.projects_path,
            self.areas_path,
            self.archives_path,
            self.daily_path,
            self.templates_path,
            self.config_path
        ]

        for subdir in self.RESOURCE_SUBDIRS:
            directories.append(self.resources_path / subdir)

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

    def _generate_filename(self, title: str, suffix: str = "md") -> str:
        """生成文件名"""
        now = datetime.now()
        date_part = now.strftime("%Y%m%d%H%M%S")
        safe_title = "".join(c for c in title[:30] if c.isalnum() or c in " _-")
        safe_title = safe_title.strip()
        if safe_title:
            return f"{date_part}_{safe_title}.{suffix}"
        return f"{date_part}_note.{suffix}"

    def _find_project_dir(self, project_name: str) -> Optional[Path]:
        """查找项目目录"""
        for project_dir in self.projects_path.rglob("*"):
            if project_dir.is_dir():
                if project_dir.name == project_name:
                    return project_dir

        # 尝试查找以项目名开头的目录
        for project_dir in self.projects_path.rglob("*"):
            if project_dir.is_dir():
                if project_dir.name.startswith(project_name):
                    return project_dir

        return None

    # Note Management

    def get_inbox_notes(self) -> List[Path]:
        """获取 Inbox 中的所有笔记"""
        return sorted(self.inbox_path.glob("*.md"))

    def get_all_notes(self, include_inbox: bool = True, include_archives: bool = False) -> List[Path]:
        """获取所有笔记"""
        notes = []

        search_dirs = [
            self.projects_path,
            self.areas_path,
            self.resources_path,
            self.daily_path
        ]

        if include_inbox:
            search_dirs.insert(0, self.inbox_path)

        if include_archives:
            search_dirs.append(self.archives_path)

        for search_dir in search_dirs:
            if search_dir.exists():
                notes.extend(search_dir.rglob("*.md"))

        return sorted(notes)

    def save_note(self, note: Note, filename: Optional[str] = None, directory: Optional[Path] = None) -> Path:
        """保存笔记到指定目录"""
        if directory is None:
            directory = self.inbox_path

        if filename is None:
            filename = self._generate_filename(note.content.title)

        filepath = directory / filename
        filepath.parent.mkdir(parents=True, exist_ok=True)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(note.to_string())

        note.filepath = str(filepath)
        return filepath

    def load_note(self, filepath: Path) -> Optional[Note]:
        """加载笔记"""
        if not filepath.exists():
            return None

        parser = MarkdownParser()

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        metadata = parser.parse_frontmatter(content)
        title = parser.extract_title(content)

        # 提取正文
        body = parser.extract_body(content)

        note = Note(
            title=title,
            body=body,
            tags=metadata.get('tags', []),
            note_type=metadata.get('type', 'note'),
            status=metadata.get('status'),
            created=metadata.get('created')
        )

        # 提取相关链接
        links = parser.extract_wikilinks(content)
        for link in links:
            note.add_link(link)

        note.filepath = str(filepath)
        return note

    def move_note(self, source: Path, target_dir: Path, new_name: Optional[str] = None) -> Optional[Path]:
        """移动笔记到目标目录"""
        if not source.exists():
            return None

        target_dir.mkdir(parents=True, exist_ok=True)

        if new_name is None:
            new_name = source.name

        target_path = target_dir / new_name

        if target_path.exists():
            # 如果目标文件已存在，添加时间戳
            timestamp = datetime.now().strftime("%H%M%S")
            name_part = new_name.rsplit('.', 1)[0]
            ext_part = new_name.rsplit('.', 1)[1] if '.' in new_name else 'md'
            target_path = target_dir / f"{name_part}_{timestamp}.{ext_part}"

        shutil.move(str(source), str(target_path))
        return target_path

    def delete_note(self, filepath: Path) -> bool:
        """删除笔记"""
        if not filepath.exists():
            return False

        filepath.unlink()
        return True

    # Project Management

    def create_project(
        self,
        name: str,
        goal: str = "",
        area: Optional[str] = None,
        tags: Optional[List[str]] = None,
        directory: Optional[str] = None
    ) -> Optional[Path]:
        """创建新项目"""
        # 确定项目目录路径
        if directory:
            project_path = self.projects_path / directory
        else:
            project_path = self.projects_path / name

        project_path.mkdir(parents=True, exist_ok=True)

        # 创建项目笔记
        project = Project(
            name=name,
            goal=goal,
            area=area,
            tags=tags
        )

        filename = f"{name}.md"
        filepath = project_path / filename

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(project.to_markdown())

        project.filepath = str(filepath)
        return filepath

    def list_projects(
        self,
        status: Optional[ProjectStatus] = None,
        area: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """列出项目"""
        projects = []

        for project_dir in self.projects_path.rglob("*.md"):
            try:
                note = self.load_note(project_dir)
                if note and note.metadata.note_type == 'project':
                    # 解析项目元数据
                    parser = MarkdownParser()
                    with open(project_dir, 'r', encoding='utf-8') as f:
                        content = f.read()

                    metadata = parser.parse_frontmatter(content)

                    # 过滤条件
                    if status and metadata.get('status') != status.value:
                        continue
                    if area and metadata.get('area') != area:
                        continue

                    projects.append({
                        'name': metadata.get('name', note.content.title),
                        'path': str(project_dir),
                        'relative_path': str(project_dir.relative_to(self.vault_path)),
                        'status': metadata.get('status', 'unknown'),
                        'area': metadata.get('area', ''),
                        'tags': metadata.get('tags', [])
                    })
            except Exception:
                continue

        return projects

    def update_project(
        self,
        name: str,
        status: Optional[ProjectStatus] = None,
        add_task: Optional[str] = None,
        update_goal: Optional[str] = None
    ) -> bool:
        """更新项目"""
        project_dir = self._find_project_dir(name)
        if not project_dir:
            return False

        # 查找项目笔记文件
        project_file = None
        for md_file in project_dir.glob("*.md"):
            if md_file.is_file():
                project_file = md_file
                break

        if not project_file:
            return False

        # 加载并更新
        parser = MarkdownParser()
        with open(project_file, 'r', encoding='utf-8') as f:
            content = f.read()

        lines = content.split('\n')
        frontmatter_end = -1
        frontmatter_start = 0 if content.startswith('---') else -1

        if frontmatter_start == 0:
            for i, line in enumerate(lines[1:], 1):
                if line.strip() == '---':
                    frontmatter_end = i
                    break

        # 更新状态
        if status and frontmatter_end > 0:
            for i in range(frontmatter_start, frontmatter_end):
                if lines[i].strip().startswith('status:'):
                    lines[i] = f"status: {status.value}"
                    break
            else:
                lines.insert(frontmatter_end - 1, f"status: {status.value}")

        # 更新目标
        if update_goal:
            for i, line in enumerate(lines):
                if line.strip() == '## 目标':
                    if i + 2 < len(lines):
                        lines[i + 2] = update_goal
                    break
            else:
                # 如果没有目标章节，添加
                for i, line in enumerate(lines):
                    if line.strip().startswith('#') and not line.strip().startswith('##'):
                        # 在标题后插入
                        lines.insert(i + 1, '')
                        lines.insert(i + 2, '## 目标')
                        lines.insert(i + 3, '')
                        lines.insert(i + 4, update_goal)
                        break

        # 添加任务
        if add_task:
            for i, line in enumerate(lines):
                if line.strip() == '## 任务':
                    # 找到任务列表结束的位置
                    task_end = i + 2
                    for j in range(i + 2, min(i + 20, len(lines))):
                        if lines[j].strip() and not lines[j].strip().startswith('- ['):
                            task_end = j
                            break

                    lines.insert(task_end, f"- [ ] {add_task}")
                    break
            else:
                # 如果没有任务章节，添加
                for i, line in enumerate(lines):
                    if line.strip() == '## 目标' or line.strip().startswith('#') and not line.strip().startswith('##'):
                        task_pos = i + 3
                        while task_pos < len(lines) and lines[task_pos].strip():
                            task_pos += 1
                        lines.insert(task_pos, '')
                        lines.insert(task_pos + 1, '## 任务')
                        lines.insert(task_pos + 2, '')
                        lines.insert(task_pos + 3, f"- [ ] {add_task}")
                        break

        # 保存
        with open(project_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))

        return True

    def archive_project(self, name: str) -> Optional[Path]:
        """归档项目到 04_Archives"""
        project_dir = self._find_project_dir(name)
        if not project_dir:
            return None

        # 移动整个项目目录
        archive_path = self.archives_path / project_dir.name

        if archive_path.exists():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            archive_path = self.archives_path / f"{project_dir.name}_{timestamp}"

        shutil.move(str(project_dir), str(archive_path))

        return archive_path

    # Search Methods
    def search_by_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        """按关键词搜索笔记"""
        results = []
        keyword_lower = keyword.lower()

        for note_file in self.get_all_notes():
            try:
                with open(note_file, 'r', encoding='utf-8') as f:
                    content = f.read()

                if keyword_lower in content.lower():
                    parser = MarkdownParser()
                    metadata = parser.parse_frontmatter(content)
                    title = parser.extract_title(content)

                    results.append({
                        'path': str(note_file),
                        'relative_path': str(note_file.relative_to(self.vault_path)),
                        'title': title,
                        'tags': metadata.get('tags', []),
                        'type': metadata.get('type', 'note')
                    })
            except Exception:
                continue

        return results

    def search_by_tag(self, tag: str) -> List[Dict[str, Any]]:
        """按标签搜索笔记"""
        results = []
        tag_lower = tag.lower()

        for note_file in self.get_all_notes():
            try:
                with open(note_file, 'r', encoding) as f:
                    content = f.read()

                parser = MarkdownParser()
                metadata = parser.parse_frontmatter(content)
                tags_str = metadata.get('tags', '')

                if tag_lower in tags_str.lower():
                    title = parser.extract_title(content)

                    results.append({
                        'path': str(note_file),
                        'relative_path': str(note_file.relative_to(self.vault_path)),
                        'title': title,
                        'tags': metadata.get('tags', []),
                        'type': metadata.get('type', 'note')
                    })
            except Exception:
                continue

        return results

    # Daily Notes

    def create_daily_note(self, date: Optional[datetime] = None) -> Path:
        """创建每日笔记"""
        if date is None:
            date = datetime.now()

        date_str = date.strftime("%Y-%m-%d")
        filename = f"{date_str}.md"
        filepath = self.daily_path / filename

        if filepath.exists():
            return filepath

        content = f"""---
type: daily
date: {date_str}
created: {date.strftime("%Y-%m-%d %H:%M:%S")}
---

# {date_str}

## 计划

## 记录

## 感悟
"""

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        return filepath

    def get_today_note(self) -> Path:
        """获取今日笔记"""
        return self.create_daily_note()

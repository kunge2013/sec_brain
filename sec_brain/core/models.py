"""
Data models for sec_brain notes and projects
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum


class NoteType(Enum):
    """笔记类型枚举"""
    NOTE = "note"
    PROJECT = "project"
    AREA = "area"
    RESOURCE = "resource"
    DAILY = "daily"


class ProjectStatus(Enum):
    """项目状态枚举"""
    ACTIVE = "active"
    ON_HOLD = "on_hold"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class TaskStatus(Enum):
    """任务状态枚举"""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    CANCELLED = "cancelled"


@dataclass
class NoteMetadata:
    """笔记元数据"""
    note_type: str = "note"
    created: Optional[str] = None
    modified: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    status: Optional[str] = None

    def __post_init__(self):
        if self.created is None:
            now = datetime.now()
            self.created = now.strftime("%Y-%m-%d %H:%M:%S")

    def to_yaml(self) -> str:
        """转换为 YAML 格式"""
        tags_str = ", ".join(self.tags) if self.tags else ""
        status_str = f"status: {self.status}\n" if self.status else ""
        modified_str = f"modified: {self.modified}\n" if self.modified else ""

        return f"""---
type: {self.note_type}
created: {self.created}
{modified_str}{status_str}tags: [{tags_str}]
---
"""


@dataclass
class NoteContent:
    """笔记内容"""
    title: str
    body: str = ""
    to_organize: str = ""
    related_links: List[str] = field(default_factory=list)
    extra_sections: Dict[str, str] = field(default_factory=dict)

    def to_markdown(self) -> str:
        """转换为 Markdown 格式"""
        related_md = "\n".join([f"- [[{link}]]" for link in self.related_links]) if self.related_links else ""

        output = [f"# {self.title}"]

        if self.body:
            output.append("")
            output.append("## Content")
            output.append("")
            output.append(self.body)

        if self.to_organize:
            output.append("")
            output.append("## To Organize")
            output.append("")
            output.append(self.to_organize)

        if related_md:
            output.append("")
            output.append("## Related Links")
            output.append("")
            output.append(related_md)

        # Add extra sections
        for section_name, section_content in self.extra_sections.items():
            if section_content:
                output.append("")
                output.append(f"## {section_name}")
                output.append("")
                output.append(section_content)

        return "\n".join(output)

    def add_section(self, name: str, content: str) -> None:
        """添加额外章节"""
        self.extra_sections[name] = content


class Note:
    """笔记实体类"""

    def __init__(
        self,
        title: str = "Untitled",
        body: str = "",
        tags: Optional[List[str]] = None,
        to_organize: str = "",
        related_links: Optional[List[str]] = None,
        note_type: str = "note",
        status: Optional[str] = None,
        created: Optional[str] = None
    ):
        self.metadata = NoteMetadata(
            note_type=note_type,
            tags=tags or [],
            status=status,
            created=created
        )
        self.content = NoteContent(
            title=title,
            body=body,
            to_organize=to_organize,
            related_links=related_links or []
        )
        self.filepath: Optional[str] = None

    def to_string(self) -> str:
        """转换为完整 Markdown 字符串"""
        return f"{self.metadata.to_yaml()}\n\n{self.content.to_markdown()}"

    def add_tag(self, tag: str) -> None:
        """添加标签"""
        if tag not in self.metadata.tags:
            self.metadata.tags.append(tag)

    def add_link(self, link: str) -> None:
        """添加相关链接"""
        if link not in self.content.related_links:
            self.content.related_links.append(link)

    def update_modified(self) -> None:
        """更新修改时间"""
        now = datetime.now()
        self.metadata.modified = now.strftime("%Y-%m-%d %H:%M:%S")


@dataclass
class Task:
    """项目任务"""
    title: str
    status: TaskStatus = TaskStatus.TODO
    priority: int = 0
    description: str = ""
    assignee: Optional[str] = None
    due_date: Optional[str] = None
    related_notes: List[str] = field(default_factory=list)

    def to_markdown(self) -> str:
        """转换为 Markdown 格式"""
        status_map = {
            TaskStatus.TODO: " ",
            TaskStatus.IN_PROGRESS: "x",
            TaskStatus.DONE: "x",
            TaskStatus.CANCELLED: "-"
        }
        checkbox = status_map.get(self.status, " ")

        line = f"- [{checkbox}] {self.title}"

        metadata = []
        if self.priority > 0:
            metadata.append(f"priority:{self.priority}")
        if self.assignee:
            metadata.append(f"assignee:{self.assignee}")
        if self.due_date:
            metadata.append(f"due:{self.due_date}")

        if metadata:
            line += f" ({', '.join(metadata)})"

        return line

    def is_complete(self) -> bool:
        """检查任务是否完成"""
        return self.status == TaskStatus.DONE

    def complete(self) -> None:
        """标记任务为完成"""
        self.status = TaskStatus.DONE


@dataclass
class ProjectMetadata:
    """项目元数据"""
    name: str
    status: ProjectStatus = ProjectStatus.ACTIVE
    created: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    area: Optional[str] = None  # 所属领域
    parent_project: Optional[str] = None  # 父项目

    def __post_init__(self):
        if self.created is None:
            now = datetime.now()
            self.created = now.strftime("%Y-%m-%d %H:%M:%S")

    def to_yaml(self) -> str:
        """转换为 YAML 格式"""
        tags_str = ", ".join(self.tags) if self.tags else ""
        area_str = f"area: {self.area}\n" if self.area else ""
        parent_str = f"parent: {self.parent_project}\n" if self.parent_project else ""

        return f"""---
type: project
name: {self.name}
status: {self.status.value}
created: {self.created}
start_date: {self.start_date or ''}
end_date: {self.end_date or ''}
{area_str}{parent_str}tags: [{tags_str}]
---
"""


class Project:
    """项目实体类"""

    def __init__(
        self,
        name: str,
        goal: str = "",
        status: ProjectStatus = ProjectStatus.ACTIVE,
        area: Optional[str] = None,
        tags: Optional[List[str]] = None
    ):
        self.metadata = ProjectMetadata(
            name=name,
            status=status,
            area=area,
            tags=tags or []
        )
        self.goal = goal
        self.tasks: List[Task] = []
        self.milestones: List[str] = []
        self.related_notes: List[str] = []
        self.references: List[str] = []
        self.filepath: Optional[str] = None

    def add_task(self, task: Task) -> None:
        """添加任务"""
        self.tasks.append(task)

    def add_task_simple(self, title: str, description: str = "") -> Task:
        """添加简单任务"""
        task = Task(title=title, description=description)
        self.tasks.append(task)
        return task

    def add_milestone(self, milestone: str) -> None:
        """添加里程碑"""
        if milestone not in self.milestones:
            self.milestones.append(milestone)

    def add_related_note(self, note_path: str) -> None:
        """添加关联笔记"""
        if note_path not in self.related_notes:
            self.related_notes.append(note_path)

    def to_markdown(self) -> str:
        """转换为 Markdown 格式"""
        output = [self.metadata.to_yaml()]
        output.append("")
        output.append(f"# {self.metadata.name}")
        output.append("")

        if self.goal:
            output.append("## 目标")
            output.append("")
            output.append(self.goal)
            output.append("")

        if self.milestones:
            output.append("## 里程碑")
            output.append("")
            for milestone in self.milestones:
                output.append(f"- {milestone}")
            output.append("")

        if self.tasks:
            output.append("## 任务")
            output.append("")
            for task in self.tasks:
                output.append(task.to_markdown())
            output.append("")

        if self.related_notes:
            output.append("## 相关笔记")
            output.append("")
            for note in self.related_notes:
                output.append(f"- [[{note}]]")
            output.append("")

        if self.references:
            output.append("## 参考资料")
            output.append("")
            for ref in self.references:
                output.append(f"- {ref}")

        return "\n".join(output)

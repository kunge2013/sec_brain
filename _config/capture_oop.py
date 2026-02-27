#!/usr/bin/env python3
"""
Capture - Quick Note Capture Script (OOP Version)
面向对象设计的笔记捕获工具
"""

import os
import sys
import argparse
import json
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any


@dataclass
class NoteMetadata:
    """笔记元数据"""
    note_type: str = "note"
    created: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if self.created is None:
            now = datetime.now()
            self.created = now.strftime("%Y-%m-%d %H:%M:%S")
    
    def to_yaml(self) -> str:
        """转换为 YAML 格式"""
        tags_str = ", ".join(self.tags) if self.tags else ""
        return f"""---
type: {self.note_type}
created: {self.created}
tags: [{tags_str}]
---
"""


@dataclass
class NoteContent:
    """笔记内容"""
    title: str
    body: str
    to_organize: str = ""
    related_links: List[str] = field(default_factory=list)
    
    def to_markdown(self) -> str:
        """转换为 Markdown 格式"""
        related_md = "\n".join([f"- [[{link}]]" for link in self.related_links]) if self.related_links else ""
        
        return f"""# {self.title}

## Content

{self.body}

## To Organize

{self.to_organize}

## Related Links

{related_md}
"""


class Note:
    """笔记实体类"""
    
    def __init__(
        self,
        title: str = "Untitled",
        body: str = "",
        tags: Optional[List[str]] = None,
        to_organize: str = "",
        related_links: Optional[List[str]] = None,
        note_type: str = "note"
    ):
        self.metadata = NoteMetadata(note_type=note_type, tags=tags or [])
        self.content = NoteContent(
            title=title,
            body=body,
            to_organize=to_organize,
            related_links=related_links or []
        )
    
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


class VaultManager:
    """Vault 管理类"""
    
    def __init__(self, vault_path: Path):
        self.vault_path = vault_path
        self.inbox_path = vault_path / "Inbox"
        self.projects_path = vault_path / "01_Projects"
        self.areas_path = vault_path / "02_Areas"
        self.resources_path = vault_path / "03_Resources"
        self.archives_path = vault_path / "04_Archives"
        self.daily_path = vault_path / "Daily"
        self.templates_path = vault_path / "Templates"
        self.config_path = vault_path / "_config"
        
        self._ensure_directories()
    
    def _ensure_directories(self) -> None:
        """确保所有目录存在"""
        directories = [
            self.inbox_path,
            self.projects_path,
            self.areas_path,
            self.resources_path / "Books",
            self.resources_path / "Articles",
            self.resources_path / "Videos",
            self.resources_path / "Tools",
            self.archives_path,
            self.daily_path,
            self.templates_path,
            self.config_path
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def get_inbox_notes(self) -> List[Path]:
        """获取 Inbox 中的所有笔记"""
        return sorted(self.inbox_path.glob("*.md"))
    
    def save_note(self, note: Note, filename: Optional[str] = None) -> Path:
        """保存笔记到 Inbox"""
        if filename is None:
            filename = self._generate_filename(note.content.title)
        
        filepath = self.inbox_path / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(note.to_string())
        
        return filepath
    
    def _generate_filename(self, title: str) -> str:
        """生成文件名"""
        now = datetime.now()
        date_part = now.strftime("%Y%m%d%H%M%S")
        safe_title = "".join(c for c in title[:20] if c.isalnum() or c in " _-")
        return f"{date_part}_{safe_title}.md" if safe_title else f"{date_part}_note.md"


class CaptureCommand:
    """Capture 命令类"""
    
    def __init__(self, vault_manager: VaultManager):
        self.vault = vault_manager
    
    def execute(
        self,
        content: str,
        title: Optional[str] = None,
        tags: Optional[List[str]] = None,
        dry_run: bool = False,
        to_organize: str = "",
        related_links: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """执行捕获命令"""
        
        # 创建笔记对象
        note = Note(
            title=title or self._extract_title(content),
            body=content,
            tags=tags,
            to_organize=to_organize,
            related_links=related_links
        )
        
        # 预览模式
        if dry_run:
            return {
                "status": "preview",
                "title": note.content.title,
                "tags": note.metadata.tags,
                "content_preview": content[:100] + "..." if len(content) > 100 else content,
                "full_content": note.to_string()
            }
        
        # 保存笔记
        filepath = self.vault.save_note(note)
        
        return {
            "status": "success",
            "filepath": str(filepath),
            "title": note.content.title,
            "tags": note.metadata.tags
        }
    
    def _extract_title(self, content: str) -> str:
        """从内容提取标题"""
        first_line = content.split('\n')[0].strip()
        return first_line[:50] if first_line else "Untitled"


class InteractiveInterface:
    """交互式界面类"""
    
    def __init__(self, command: CaptureCommand):
        self.command = command
    
    def run(self) -> None:
        """运行交互式界面"""
        print("=" * 50)
        print("  Capture - Quick Note Capture (Interactive)")
        print("=" * 50)
        
        title = input("\n[1/3] Title (optional, press Enter to skip): ").strip() or None
        
        tags_input = input("[2/3] Tags (comma separated): ").strip()
        tags = [t.strip() for t in tags_input.split(",")] if tags_input else []
        
        print("\n[3/3] Enter content (Ctrl+D or --- to end):")
        content_lines = []
        try:
            for line in sys.stdin:
                if line.strip() == "---":
                    break
                content_lines.append(line)
        except KeyboardInterrupt:
            print("\n\nCancelled.")
            return
        
        content = "".join(content_lines).strip()
        if not content:
            print("Error: Content cannot be empty.")
            return
        
        # 预览
        print("\n" + "=" * 50)
        print("  Preview")
        print("=" * 50)
        print(f"Title: {title or 'Untitled'}")
        print(f"Tags: {', '.join(tags) if tags else 'none'}")
        print(f"Content: {content[:150]}...")
        
        confirm = input("\nSave this note? (y/n): ").strip().lower()
        if confirm != 'y':
            print("Cancelled.")
            return
        
        # 执行捕获
        result = self.command.execute(content, title, tags)
        
        if result["status"] == "success":
            print(f"\nSaved: {result['filepath']}")
            print(f"       Title: {result['title']}")
            print(f"       Tags: {', '.join(result['tags']) if result['tags'] else 'none'}")


class OutputFormatter:
    """输出格式化类"""
    
    @staticmethod
    def format_result(result: Dict[str, Any], output_format: str = "text") -> str:
        """格式化输出结果"""
        if output_format == "json":
            return json.dumps(result, ensure_ascii=False, indent=2)
        
        if result["status"] == "success":
            return f"Saved: {result['filepath']}"
        elif result["status"] == "preview":
            output = ["Preview (dry-run):"]
            output.append(f"  Title: {result['title']}")
            output.append(f"  Tags: {', '.join(result['tags']) if result['tags'] else 'none'}")
            output.append(f"  Content: {result['content_preview']}")
            return "\n".join(output)
        
        return "Unknown status"


class CaptureApp:
    """Capture 应用主类"""
    
    def __init__(self, vault_path: Optional[Path] = None):
        vault_path = vault_path or Path("/root/workspace/knowage_mgr")
        self.vault_manager = VaultManager(vault_path)
        self.command = CaptureCommand(self.vault_manager)
        self.interactive = InteractiveInterface(self.command)
        self.formatter = OutputFormatter()
    
    def run_from_cli(self, args: Optional[List[str]] = None) -> None:
        """从命令行运行"""
        parser = self._create_parser()
        parsed_args = parser.parse_args(args)
        
        # 交互模式
        if parsed_args.interactive or (not parsed_args.content and not sys.stdin.isatty()):
            if sys.stdin.isatty():
                self.interactive.run()
            else:
                content = sys.stdin.read().strip()
                if not content:
                    print("Error: Content cannot be empty.", file=sys.stderr)
                    sys.exit(1)
                
                tags = [t.strip() for t in parsed_args.tags.split(",")] if parsed_args.tags else []
                result = self.command.execute(content, parsed_args.title, tags)
                print(self.formatter.format_result(result, "json" if parsed_args.json else "text"))
            return
        
        # 直接模式
        if not parsed_args.content:
            parser.print_help()
            sys.exit(1)
        
        tags = [t.strip() for t in parsed_args.tags.split(",")] if parsed_args.tags else []
        result = self.command.execute(
            parsed_args.content,
            parsed_args.title,
            tags,
            dry_run=parsed_args.dry_run
        )
        
        print(self.formatter.format_result(result, "json" if parsed_args.json else "text"))
    
    def _create_parser(self) -> argparse.ArgumentParser:
        """创建参数解析器"""
        parser = argparse.ArgumentParser(
            description="Capture - Quick Note Capture Script (OOP Version)",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  python capture.py -c "A quick thought"
  python capture.py -t "Title" -c "Content" --tags tag1,tag2
  python capture.py -i
  echo "Content" | python capture.py
            """
        )
        
        parser.add_argument('-c', '--content', help='Note content')
        parser.add_argument('-t', '--title', help='Note title')
        parser.add_argument('--tags', help='Tags (comma separated)', default='')
        parser.add_argument('-i', '--interactive', action='store_true', help='Interactive mode')
        parser.add_argument('-j', '--json', action='store_true', help='Output JSON format')
        parser.add_argument('--dry-run', action='store_true', help='Preview only, do not create file')
        
        return parser


def main():
    """主入口函数"""
    app = CaptureApp()
    app.run_from_cli()


if __name__ == "__main__":
    main()

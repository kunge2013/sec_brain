#!/usr/bin/env python3
import os
import sys
import argparse
import json
from datetime import datetime
from pathlib import Path

VAULT_PATH = Path("/root/workspace/knowage_mgr")
INBOX_PATH = VAULT_PATH / "Inbox"
TEMPLATE_PATH = VAULT_PATH / "Templates" / "快速捕获.md"


def load_template():
    if TEMPLATE_PATH.exists():
        with open(TEMPLATE_PATH, 'r', encoding='utf-8') as f:
            return f.read()
    return """---
type: note
created: {{date:YYYY-MM-DD}}
tags: []
---

# 标题

## 内容

## 待整理分类

## 相关链接
"""


def generate_filename(title: str = None) -> str:
    now = datetime.now()
    date_part = now.strftime("%Y%m%d%H%M%S")
    if title:
        short_title = "".join(c for c in title[:20] if c.isalnum() or c in " _-")
        return f"{date_part}_{short_title}.md"
    return f"{date_part}_note.md"


def create_note(content: str, title: str = None, tags: list = None) -> Path:
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")

    if not tags:
        tags = []

    frontmatter = f"""---
type: note
created: {date_str} {time_str}
tags: [{', '.join(tags)}]
---
"""

    if not title:
        title = content.split('\n')[0][:50] if content else "Untitled"

    note_content = f"""{frontmatter}

# {title}

## Content

{content}

## To Organize

## Related Links
"""

    filename = generate_filename(title)
    filepath = INBOX_PATH / filename

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(note_content)

    return filepath


def interactive_mode():
    print("Capture - Quick Note Capture")
    print("=" * 40)

    title = input("Title (optional, press Enter to skip): ").strip() or None

    tags_input = input("Tags (comma separated): ").strip()
    tags = [t.strip() for t in tags_input.split(",")] if tags_input else []

    print("\nEnter note content (Ctrl+D or --- to end):")
    content_lines = []
    try:
        for line in sys.stdin:
            if line.strip() == "---":
                break
            content_lines.append(line)
    except KeyboardInterrupt:
        print("\n\nCancelled")
        return

    content = "".join(content_lines).strip()
    if not content:
        print("Content cannot be empty")
        return

    filepath = create_note(content, title, tags)

    print(f"\nNote created: {filepath}")
    print(f"   Title: {title or 'Untitled'}")
    print(f"   Tags: {', '.join(tags) if tags else 'none'}")


def main():
    parser = argparse.ArgumentParser(
        description="Capture - Quick Note Capture Script",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument('-c', '--content', help='Note content')
    parser.add_argument('-t', '--title', help='Note title')
    parser.add_argument('--tags', help='Tags (comma separated)', default='')
    parser.add_argument('-i', '--interactive', action='store_true', help='Interactive mode')
    parser.add_argument('-j', '--json', action='store_true', help='Output JSON format')
    parser.add_argument('--dry-run', action='store_true', help='Preview only, do not create file')

    args = parser.parse_args()

    INBOX_PATH.mkdir(parents=True, exist_ok=True)

    tags = [t.strip() for t in args.tags.split(",")] if args.tags else []

    if args.interactive or (not args.content and not sys.stdin.isatty()):
        if sys.stdin.isatty():
            interactive_mode()
        else:
            content = sys.stdin.read().strip()
            if not content:
                print("Content cannot be empty", file=sys.stderr)
                sys.exit(1)
            filepath = create_note(content, args.title, tags)
            if args.json:
                print(json.dumps({
                    "status": "success",
                    "filepath": str(filepath),
                    "title": args.title or "Untitled",
                    "tags": tags
                }, ensure_ascii=False))
            else:
                print(filepath)
        return

    if not args.content:
        parser.print_help()
        sys.exit(1)

    if args.dry_run:
        print("Preview (dry-run):")
        print(f"   Title: {args.title or 'Untitled'}")
        print(f"   Tags: {', '.join(tags) if tags else 'none'}")
        print(f"   Content: {args.content[:100]}...")
        return

    filepath = create_note(args.content, args.title, tags)

    if args.json:
        print(json.dumps({
            "status": "success",
            "filepath": str(filepath),
            "title": args.title.title or "Untitled",
            "tags": tags
        }, ensure_ascii=False))
    else:
        print(filepath)


if __name__ == "__main__":
    main()

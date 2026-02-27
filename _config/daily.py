#!/usr/bin/env python3
"""Daily Note - 每日笔记脚本"""

import os
import sys
import argparse
from datetime import datetime
from pathlib import Path

VAULT_PATH = Path("/root/workspace/knowage_mgr")
DAILY_PATH = VAULT_PATH / "Daily"
TEMPLATE_PATH = VAULT_PATH / "Templates" / "每日笔记.md"


def create_daily_note(date: str = None) -> Path:
    """创建每日笔记"""
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    
    filename = f"{date}.md"
    filepath = DAILY_PATH / filename
    
    # 如果已存在，直接返回
    if filepath.exists():
        return filepath
    
    # 创建新笔记
    now = datetime.now()
    content = f"""---
type: daily
date: {date}
tags: [daily]
---

# {date}

## 今日重点

## 记录

## 待办
- [ ] 

## 相关笔记
"""
    
    # 确保目录存在
    DAILY_PATH.mkdir(parents=True, exist_ok=True)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return filepath


def main():
    parser = argparse.ArgumentParser(description="Daily Note - 每日笔记脚本")
    parser.add_argument('-d', '--date', help='指定日期 (YYYY-MM-DD)')
    args = parser.parse_args()
    
    filepath = create_daily_note(args.date)
    
    print(f"Daily note: {filepath}")
    
    # 显示文件内容
    with open(filepath, 'r', encoding='utf-8') as f:
        print(f.read())


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
sec_brain CLI - Unified command line interface
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

# Add parent directory to path for module import
parent_dir = Path(__file__).parent.parent
if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))

from sec_brain.commands import (
    CaptureCommand,
    ProjectCommand,
    SummarizeCommand,
    LinkCommand,
    OrganizeCommand,
    SearchCommand,
    QueryCommand,
    DailyCommand
)

# Default vault path
DEFAULT_VAULT_PATH = Path("/root/workspace/knowage_mgr")


def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        description="sec_brain - 知识管理系统命令行工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
可用命令:
  capture    快速捕获笔记到 Inbox
  project    项目管理
  summarize  笔记总结
  link       笔记关联
  organize   整理 Inbox
  search     搜索笔记
  query      知识问答
  daily      每日笔记

示例:
  secbrain capture -c "一条快速想法"
  secbrain project create --name "新项目" --goal "目标"
  secbrain summarize --inbox
  secbrain organize --confirm
        """
    )

    parser.add_argument(
        '--vault',
        type=str,
        default=str(DEFAULT_VAULT_PATH),
        help='Vault 路径 (默认: /root/workspace/knowage_mgr)'
    )

    parser.add_argument(
        '--json',
        action='store_true',
        help='JSON 输出格式'
    )

    subparsers = parser.add_subparsers(
        dest='command',
        help='可用命令'
    )

    # capture 命令
    capture_parser = subparsers.add_parser('capture', help='快速捕获笔记')
    capture_parser.add_argument('-c', '--content', help='笔记内容')
    capture_parser.add_argument('-t', '--title', help='笔记标题')
    capture_parser.add_argument('--tags', help='标签 (逗号分隔)', default='')
    capture_parser.add_argument('--dry-run', action='store_true', help='预览模式')
    capture_parser.add_argument('--to-organize', help='待整理说明', default='')
    capture_parser.add_argument('--related-links', help='相关链接 (逗号分隔)', default='')

    # project 命令
    project_parser = subparsers.add_parser('project', help='项目管理')
    project_subparsers = project_parser.add_subparsers(dest='action')

    # project create
    project_create = project_subparsers.add_parser('create', help='创建项目')
    project_create.add_argument('--name', required=True, help='项目名称')
    project_create.add_argument('--goal', help='项目目标', default='')
    project_create.add_argument('--area', help='所属领域')
    project_create.add_argument('--tags', help='标签 (逗号分隔)', default='')
    project_create.add_argument('--directory', help='子目录')
    project_create.add_argument('--dry-run', action='store_true', help='预览模式')

    # project list
    project_list = project_subparsers.add_parser('list', help='列出项目')
    project_list.add_argument('--status', help='按状态过滤 (active/completed/archived)')
    project_list.add_argument('--area', help='按领域过滤')

    # project update
    project_update = project_subparsers.add_parser('update', help='更新项目')
    project_update.add_argument('--name', required=True, help='项目名称')
    project_update.add_argument('--status', help='新状态')
    project_update.add_argument('--add-task', help='添加任务')
    project_update.add_argument('--update-goal', help='更新目标')

    # project archive
    project_archive = project_subparsers.add_parser('archive', help='归档项目')
    project_archive.add_argument('--name', required=True, help='项目名称')
    project_archive.add_argument('--dry-run', action='store_true', help='预览模式')

    # summarize 命令
    summarize_parser = subparsers.add_parser('summarize', help='笔记总结')
    summarize_parser.add_argument('--note', help='指定笔记路径')
    summarize_parser.add_argument('--inbox', action='store_true', help='总结 Inbox 所有笔记')
    summarize_parser.add_argument('--dir', help='总结指定目录')
    summarize_parser.add_argument('--max-length', type=int, default=200, help='最大摘要长度')

    # link 命令
    link_parser = subparsers.add_parser('link', help='笔记关联')
    link_subparsers = link_parser.add_subparsers(dest='action')

    # link create
    link_create = link_subparsers.add_parser('create', help='创建链接')
    link_create.add_argument('--source', required=True, help='源笔记路径')
    link_create.add_argument('--target', required=True, help='目标笔记路径')
    link_create.add_argument('--bidirectional', action='store_true', help='双向链接')
    link_create.add_argument('--dry-run', action='store_true', help='预览模式')

    # link suggest
    link_suggest = link_subparsers.add_parser('suggest', help='建议关联')
    link_suggest.add_argument('--note', required=True, help='笔记路径')
    link_suggest.add_argument('--limit', type=int, default=5, help='建议数量')

    # link auto
    link_auto = link_subparsers.add_parser('auto', help='自动关联')
    link_auto.add_argument('--note', help='笔记路径')
    link_auto.add_argument('--inbox', action='store_true', help='自动关联 Inbox')
    link_auto.add_argument('--dir', help='自动关联目录')
    link_auto.add_argument('--dry-run', action='store_true', help='预览模式')

    # link list
    link_list = link_subparsers.add_parser('list', help='列出链接')
    link_list.add_argument('--note', help='笔记路径 (不指定则列出所有)')

    # organize 命令
    organize_parser = subparsers.add_parser('organize', help='整理 Inbox')
    organize_parser.add_argument('--dry-run', action='store_true', help='仅分析，不执行', default=True)
    organize_parser.add_argument('--confirm', action='store_true', help='确认并执行')
    organize_parser.add_argument('--auto-link', action='store_true', help='自动创建链接')

    # search 命令
    search_parser = subparsers.add_parser('search', help='搜索笔记')
    search_parser.add_argument('keyword', help='搜索关键词')
    search_parser.add_argument('--limit', type=int, default=10, help='结果数量限制')

    # query 命令
    query_parser = subparsers.add_parser('query', help='知识问答')
    query_parser.add_argument('question', help='问题')

    # daily 命令
    daily_parser = subparsers.add_parser('daily', help='每日笔记')
    daily_subparsers = daily_parser.add_subparsers(dest='action')

    # daily create
    daily_create = daily_subparsers.add_parser('create', help='创建每日笔记')
    daily_create.add_argument('--date', help='日期 (YYYY-MM-DD)')

    # daily today
    daily_subparsers.add_parser('today', help='今日笔记')

    # daily list
    daily_list = daily_subparsers.add_parser('list', help='列出每日笔记')
    daily_list.add_argument('--limit', type=int, default=10, help='结果数量限制')

    return parser


def main(args: Optional[list] = None) -> int:
    """主函数"""
    parser = create_parser()
    parsed_args = parser.parse_args(args)

    if not parsed_args.command:
        parser.print_help()
        return 0

    vault_path = Path(parsed_args.vault)
    output_format = 'json' if parsed_args.json else 'text'

    try:
        if parsed_args.command == 'capture':
            cmd = CaptureCommand(vault_path)
            tags = [t.strip() for t in parsed_args.tags.split(',')] if parsed_args.tags else []
            links = [l.strip() for l in parsed_args.related_links.split(',')] if parsed_args.related_links else []

            result = cmd.run(
                content=parsed_args.content,
                title=parsed_args.title,
                tags=tags,
                dry_run=parsed_args.dry_run,
                to_organize=parsed_args.to_organize,
                related_links=links,
                output_format=output_format
            )

        elif parsed_args.command == 'project':
            cmd = ProjectCommand(vault_path)
            action = getattr(parsed_args, 'action', 'list')
            tags = [t.strip() for t in parsed_args.tags.split(',')] if getattr(parsed_args, 'tags', '') else []

            kwargs = {
                'action': action,
                'output_format': output_format
            }

            if action == 'create':
                kwargs.update({
                    'name': parsed_args.name,
                    'goal': parsed_args.goal,
                    'area': parsed_args.area,
                    'tags': tags,
                    'directory': parsed_args.directory,
                    'dry_run': parsed_args.dry_run
                })
            elif action == 'list':
                kwargs.update({
                    'status': parsed_args.status,
                    'area': parsed_args.area
                })
            elif action == 'update':
                kwargs.update({
                    'name': parsed_args.name,
                    'status': parsed_args.status,
                    'add_task': parsed_args.add_task,
                    'update_goal': parsed_args.update_goal
                })
            elif action == 'archive':
                kwargs.update({
                    'name': parsed_args.name,
                    'dry_run': parsed_args.dry_run
                })

            result = cmd.run(**kwargs)

        elif parsed_args.command == 'summarize':
            cmd = SummarizeCommand(vault_path)

            result = cmd.run(
                note=parsed_args.note,
                inbox=parsed_args.inbox,
                dir=parsed_args.dir,
                max_length=parsed_args.max_length,
                output_format=output_format
            )

        elif parsed_args.command == 'link':
            cmd = LinkCommand(vault_path)
            action = getattr(parsed_args, 'action', 'list')

            kwargs = {
                'action': action,
                'output_format': output_format
            }

            if action == 'create':
                kwargs.update({
                    'source': parsed_args.source,
                    'target': parsed_args.target,
                    'bidirectional': parsed_args.bidirectional,
                    'dry_run': parsed_args.dry_run
                })
            elif action == 'suggest':
                kwargs.update({
                    'note': parsed_args.note,
                    'limit': parsed_args.limit
                })
            elif action == 'auto':
                kwargs.update({
                    'note': parsed_args.note,
                    'inbox': parsed_args.inbox,
                    'directory': parsed_args.dir,
                    'dry_run': parsed_args.dry_run
                })
            elif action == 'list':
                kwargs.update({
                    'note': parsed_args.note
                })

            result = cmd.run(**kwargs)

        elif parsed_args.command == 'organize':
            cmd = OrganizeCommand(vault_path)

            result = cmd.run(
                dry_run=parsed_args.dry_run,
                auto_link=parsed_args.auto_link,
                confirm=parsed_args.confirm,
                output_format=output_format
            )

        elif parsed_args.command == 'search':
            cmd = SearchCommand(vault_path)

            result = cmd.run(
                keyword=parsed_args.keyword,
                limit=parsed_args.limit,
                output_format=output_format
            )

        elif parsed_args.command == 'query':
            cmd = QueryCommand(vault_path)

            result = cmd.run(
                question=parsed_args.question,
                output_format=output_format
            )

        elif parsed_args.command == 'daily':
            cmd = DailyCommand(vault_path)
            action = getattr(parsed_args, 'action', 'today')

            kwargs = {
                'action': action,
                'output_format': output_format
            }

            if action == 'create':
                kwargs['date'] = parsed_args.date
            elif action == 'list':
                kwargs['limit'] = parsed_args.limit

            result = cmd.run(**kwargs)

        else:
            print(f"Unknown command: {parsed_args.command}", file=sys.stderr)
            return 1

        print(result)
        return 0

    except KeyboardInterrupt:
        print("\n操作已取消")
        return 130
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

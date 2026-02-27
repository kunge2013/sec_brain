"""
Project Command - Manage projects
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

from .base import BaseCommand
from ..core.models import ProjectStatus


class ProjectCommand(BaseCommand):
    """项目管理命令类"""

    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行项目命令"""
        action = kwargs.get('action', 'list')

        if action == 'create':
            return self._create_project(
                kwargs.get('name'),
                kwargs.get('goal', ''),
                kwargs.get('area'),
                kwargs.get('tags', []),
                kwargs.get('directory'),
                dry_run=kwargs.get('dry_run', False)
            )
        elif action == 'list':
            return self._list_list_projects(
                status=kwargs.get('status'),
                area=kwargs.get('area')
            )
        elif action == 'update':
            return self._update_project(
                kwargs.get('name'),
                status=kwargs.get('status'),
                add_task=kwargs.get('add_task'),
                update_goal=kwargs.get('update_goal')
            )
        elif action == 'archive':
            return self._archive_project(
                kwargs.get('name'),
                dry_run=kwargs.get('dry_run', False)
            )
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
            lines = ["✓ 项目操作成功"]
            if 'filepath' in result:
                lines.append(f"  文件: {result['filepath']}")
            if 'name' in result:
                lines.append(f"  名称: {result['name']}")
            if 'message' in result:
                lines.append(f"  {result['message']}")
            return "\n".join(lines)

        elif result['status'] == 'error':
            return f"✗ 错误: {result.get('message', 'Unknown error')}"

        elif result['status'] == 'dry_run':
            lines = ["[Dry Run] 预览操作:"]
            if 'message' in result:
                lines.append(f"  {result['message']}")
            if 'filepath' in result:
                lines.append(f"  将创建: {result['filepath']}")
            return "\n".join(lines)

        # 格式化项目列表
        if 'projects' in result:
            return self.formatter.format_project_list(result['projects'])

        return str(result)

    def _create_project(
        self,
        name: Optional[str],
        goal: str,
        area: Optional[str],
        tags: List[str],
        directory: Optional[str],
        dry_run: bool = False
    ) -> Dict[str, Any]:
        """创建新项目"""
        if not name:
            return {
                'status': 'error',
                'message': '项目名称不能为空'
            }

        if dry_run:
            project_dir = directory or name
            target_path = self.vault.projects_path / project_dir / f"{name}.md"
            return {
                'status': 'dry_run',
                'message': f'将创建项目 "{name}"',
                'filepath': str(target_path),
                'name': name,
                'goal': goal,
                'area': area,
                'tags': tags
            }

        filepath = self.vault.create_project(
            name=name,
            goal=goal,
            area=area,
            tags=tags,
            directory=directory
        )

        if filepath:
            return {
                'status': 'success',
                'filepath': str(filepath),
                'name': name,
                'message': f'项目 "{name}" 创建成功'
            }
        else:
            return {
                'status': 'error',
                'message': '创建项目失败'
            }

    def _list_list_projects(
        self,
        status: Optional[str],
        area: Optional[str]
    ) -> Dict[str, Any]:
        """列出项目"""
        # 解析状态
        status_enum = None
        if status:
            try:
                status_enum = ProjectStatus(status)
            except ValueError:
                pass

        projects = self.vault.list_projects(status=status_enum, area=area)

        return {
            'status': 'success',
            'count': len(projects),
            'projects': projects,
            'filters': {'status': status, 'area': area}
        }

    def _update_project(
        self,
        name: Optional[str],
        status: Optional[str],
        add_task: Optional[str],
        update_goal: Optional[str]
    ) -> Dict[str, Any]:
        """更新项目"""
        if not name:
            return {
                'status': 'error',
                'message': '项目名称不能为空'
            }

        # 解析状态
        status_enum = None
        if status:
            try:
                status_enum = ProjectStatus(status)
            except ValueError:
                return {
                    'status': 'error',
                    'message': f'无效的状态: {status}'
                }

        if not status_enum and not add_task and not update_goal:
            return {
                'status': 'error',
                'message': '至少需要指定一个更新项 (status, add_task, update_goal)'
            }

        success = self.vault.update_project(
            name=name,
            status=status_enum,
            add_task=add_task,
            update_goal=update_goal
        )

        if success:
            message = f'项目 "{name}" 更新成功'
            updates = []
            if status_enum:
                updates.append(f'状态 → {status_enum.value}')
            if add_task:
                updates.append(f'添加任务: {add_task}')
            if update_goal:
                updates.append(f'更新目标')

            return {
                'status': 'success',
                'name': name,
                'message': message,
                'updates': updates
            }
        else:
            return {
                'status': 'error',
                'message': f'项目 "{name}" 不存在或更新失败'
            }

    def _archive_project(
        self,
        name: Optional[str],
        dry_run: bool = False
    ) -> Dict[str, Any]:
        """归档项目"""
        if not name:
            return {
                'status': 'error',
                'message': '项目名称不能为空'
            }

        if dry_run:
            return {
                'status': 'dry_run',
                'message': f'将归档项目 "{name}"',
                'name': name
            }

        archive_path = self.vault.archive_project(name)

        if archive_path:
            return {
                'status': 'success',
                'filepath': str(archive_path),
                'name': name,
                'message': f'项目 "{name}" 已归档'
            }
        else:
            return {
                'status': 'error',
                'message': f'项目 "{name}" 不存在或归档失败'
            }

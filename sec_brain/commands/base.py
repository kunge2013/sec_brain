"""
Base Command Class - Abstract base for all的所有命令
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Any, Optional

from ..core.vault import VaultManager
from ..ui.formatter import OutputFormatter


class BaseCommand(ABC):
    """命令基类"""

    def __init__(self, vault_path: Optional[Path] = None):
        self.vault = VaultManager(vault_path)
        self.formatter = OutputFormatter()

    @abstractmethod
    def execute(self, **kwargs) -> Dict[str, Any]:
        """执行命令，返回结果字典"""
        pass

    @abstractmethod
    def format_result(self, result: Dict[str, Any], output_format: str = "text") -> str:
        """格式化结果"""
        pass

    def run(self, **kwargs) -> str:
        """运行命令并返回格式化结果"""
        output_format = kwargs.pop('output_format', 'text')
        result = self.execute(**kwargs)
        return self.format_result(result, output_format)

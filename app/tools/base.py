"""The Tool abstraction (fill in its four fields and call()), and the
registry that holds the tools by name, in the order they were added."""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional


class Tool(ABC):
    name: str = ""
    description: str = ""
    input_schema: dict = {"type": "object", "properties": {}}
    read_only: bool = True

    @abstractmethod
    def call(self, args: dict) -> str: ...

    def definition(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": self.input_schema,
            "annotations": {"readOnlyHint": self.read_only},
        }


class ToolRegistry:
    def __init__(self, tools: Optional[List[Tool]] = None):
        self._tools: Dict[str, Tool] = {}
        for t in tools or []:
            self.add(t)

    def add(self, tool: Tool) -> None:
        if tool.name in self._tools:
            raise ValueError(f"two tools named {tool.name}")
        self._tools[tool.name] = tool

    def find(self, name: str) -> Optional[Tool]:
        return self._tools.get(name)

    def definitions(self) -> List[dict]:
        return [t.definition() for t in self._tools.values()]

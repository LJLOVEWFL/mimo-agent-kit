"""Tool registry with decorator-based registration."""

from __future__ import annotations

from typing import Any, Callable

from mimo_agent.tools.base import BaseTool


class ToolRegistry:
    """Central registry for tools."""

    def __init__(self) -> None:
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> BaseTool | None:
        return self._tools.get(name)

    def list_tools(self) -> list[str]:
        return list(self._tools.keys())

    def get_schemas(self) -> list[dict[str, Any]]:
        return [t.get_schema() for t in self._tools.values()]

    async def execute(self, name: str, **kwargs: Any) -> str:
        tool = self._tools.get(name)
        if not tool:
            return f"Error: Tool '{name}' not found"
        try:
            return await tool.run(**kwargs)
        except Exception as e:
            return f"Error executing {name}: {e}"


_global_registry = ToolRegistry()


def tool(cls: type[BaseTool]) -> type[BaseTool]:
    """Decorator to register a tool class."""
    instance = cls()
    _global_registry.register(instance)
    return cls


def get_global_registry() -> ToolRegistry:
    return _global_registry

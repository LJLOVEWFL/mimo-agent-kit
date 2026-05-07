"""Base tool class with automatic schema generation."""

from __future__ import annotations

import inspect
from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel


class BaseTool(ABC):
    """Abstract base class for all tools."""

    name: str = ""
    description: str = ""

    @abstractmethod
    async def run(self, **kwargs: Any) -> str:
        """Execute the tool and return result as string."""

    def get_schema(self) -> dict[str, Any]:
        """Generate OpenAI-compatible function schema."""
        sig = inspect.signature(self.run)
        properties: dict[str, Any] = {}
        required: list[str] = []

        for param_name, param in sig.parameters.items():
            if param_name == "self":
                continue
            prop: dict[str, Any] = {"type": "string"}
            if param.annotation != inspect.Parameter.empty:
                prop["type"] = self._python_type_to_json(param.annotation)
            if param.default == inspect.Parameter.empty:
                required.append(param_name)
            properties[param_name] = prop

        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                },
            },
        }

    @staticmethod
    def _python_type_to_json(tp: type) -> str:
        mapping = {
            str: "string",
            int: "integer",
            float: "number",
            bool: "boolean",
            list: "array",
            dict: "object",
        }
        return mapping.get(tp, "string")

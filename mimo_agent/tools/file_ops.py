"""File operation tools."""

from __future__ import annotations

from pathlib import Path

from mimo_agent.tools.base import BaseTool
from mimo_agent.tools.registry import tool


@tool
class ReadFileTool(BaseTool):
    name = "read_file"
    description = "Read the contents of a file at the given path."

    async def run(self, path: str) -> str:
        try:
            p = Path(path)
            if not p.exists():
                return f"Error: File not found: {path}"
            if p.stat().st_size > 1_000_000:
                return "Error: File too large (>1MB)"
            return p.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            return f"Error reading file: {e}"


@tool
class WriteFileTool(BaseTool):
    name = "write_file"
    description = "Write content to a file at the given path. Creates parent directories if needed."

    async def run(self, path: str, content: str) -> str:
        try:
            p = Path(path)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
            return f"Successfully wrote {len(content)} chars to {path}"
        except Exception as e:
            return f"Error writing file: {e}"


@tool
class ListDirectoryTool(BaseTool):
    name = "list_directory"
    description = "List files and directories at the given path."

    async def run(self, path: str = ".") -> str:
        try:
            p = Path(path)
            if not p.exists():
                return f"Error: Directory not found: {path}"
            entries = []
            for item in sorted(p.iterdir()):
                prefix = "[dir]" if item.is_dir() else "[file]"
                entries.append(f"{prefix} {item.name}")
            return "\n".join(entries) or "(empty directory)"
        except Exception as e:
            return f"Error listing directory: {e}"

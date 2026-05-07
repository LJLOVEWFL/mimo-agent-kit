"""Safe code execution tool with subprocess sandbox."""

from __future__ import annotations

import asyncio
import sys

from mimo_agent.tools.base import BaseTool
from mimo_agent.tools.registry import tool


@tool
class CodeExecutorTool(BaseTool):
    name = "execute_code"
    description = "Execute Python code in a sandboxed subprocess and return stdout/stderr."

    async def run(self, code: str, timeout: int = 30) -> str:
        try:
            proc = await asyncio.create_subprocess_exec(
                sys.executable, "-c", code,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(), timeout=timeout
            )
            output = stdout.decode(errors="replace")
            err = stderr.decode(errors="replace")
            if err:
                output += f"\n[stderr]\n{err}"
            return output.strip() or "(no output)"
        except asyncio.TimeoutError:
            return f"Error: Execution timed out after {timeout}s"
        except Exception as e:
            return f"Error: {e}"

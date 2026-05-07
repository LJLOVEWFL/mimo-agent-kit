"""Executor agent that runs subtasks, with optional parallelism."""

from __future__ import annotations

import asyncio

from mimo_agent.agent.base import BaseAgent
from mimo_agent.models import TaskResult


class ExecutorAgent(BaseAgent):
    """Agent that executes planned subtasks."""

    def __init__(self, **kwargs) -> None:
        kwargs.setdefault("name", "executor_agent")
        super().__init__(**kwargs)

    async def execute_plan(self, subtasks: list[dict]) -> list[TaskResult]:
        """Execute a list of subtasks respecting dependencies."""
        completed: dict[int, TaskResult] = {}
        remaining = list(subtasks)

        while remaining:
            # Find tasks whose dependencies are satisfied
            ready = [
                t for t in remaining
                if all(dep in completed for dep in t.get("depends_on", []))
            ]
            if not ready:
                break

            # Execute ready tasks in parallel
            tasks = []
            for subtask in ready:
                context = self._build_context(subtask, completed)
                tasks.append(self._execute_one(subtask, context))

            results = await asyncio.gather(*tasks, return_exceptions=True)

            for subtask, result in zip(ready, results):
                if isinstance(result, Exception):
                    result = TaskResult(
                        task_id=str(subtask["id"]),
                        agent_name=self.name,
                        output="",
                        success=False,
                        error=str(result),
                    )
                completed[subtask["id"]] = result
                remaining.remove(subtask)

        return list(completed.values())

    def _build_context(self, subtask: dict, completed: dict[int, TaskResult]) -> str:
        deps = subtask.get("depends_on", [])
        if not deps:
            return ""
        parts = []
        for dep_id in deps:
            if dep_id in completed:
                parts.append(f"Result from step {dep_id}: {completed[dep_id].output}")
        return "\n".join(parts)

    async def _execute_one(self, subtask: dict, context: str) -> TaskResult:
        task_desc = subtask["description"]
        if context:
            task_desc = f"Context:\n{context}\n\nTask: {task_desc}"
        return await self.run(task_desc)

    def describe(self) -> str:
        return f"Executor Agent '{self.name}' - runs planned subtasks with parallel support"

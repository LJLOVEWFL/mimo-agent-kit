"""Parallel execution of multiple agents."""

from __future__ import annotations

import asyncio
import logging

from mimo_agent.models import TaskResult

logger = logging.getLogger(__name__)


class ParallelRunner:
    """Run multiple agent tasks in parallel and collect results."""

    def __init__(self, name: str = "parallel") -> None:
        self.name = name
        self._tasks: list[tuple[str, str]] = []  # (agent_name, task)

    def add_task(self, agent_name: str, task: str) -> ParallelRunner:
        self._tasks.append((agent_name, task))
        return self

    async def run(self, agents: dict) -> list[TaskResult]:
        """Execute all tasks in parallel using the provided agents dict.

        Args:
            agents: Dict mapping agent_name to agent instance with .run() method.
        """
        async def _run_one(name: str, task: str) -> TaskResult:
            agent = agents.get(name)
            if not agent:
                return TaskResult(
                    task_id=name,
                    agent_name=name,
                    output="",
                    success=False,
                    error=f"Agent '{name}' not found",
                )
            logger.info("Parallel task '%s' starting", name)
            result = await agent.run(task)
            logger.info("Parallel task '%s' done (success=%s)", name, result.success)
            return result

        coros = [_run_one(name, task) for name, task in self._tasks]
        results = await asyncio.gather(*coros, return_exceptions=True)

        final: list[TaskResult] = []
        for (name, _), result in zip(self._tasks, results):
            if isinstance(result, Exception):
                final.append(TaskResult(
                    task_id=name,
                    agent_name=name,
                    output="",
                    success=False,
                    error=str(result),
                ))
            else:
                final.append(result)
        return final

    def describe(self) -> str:
        names = [name for name, _ in self._tasks]
        return f"ParallelRunner '{self.name}': {', '.join(names)}"

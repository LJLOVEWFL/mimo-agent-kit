"""Sequential pipeline for chaining agent tasks."""

from __future__ import annotations

import logging
from typing import Callable, Awaitable

from mimo_agent.models import TaskResult

logger = logging.getLogger(__name__)

StepFn = Callable[[str], Awaitable[TaskResult]]


class Pipeline:
    """Sequential pipeline: each step's output feeds into the next step's input."""

    def __init__(self, name: str = "pipeline") -> None:
        self.name = name
        self._steps: list[tuple[str, StepFn]] = []

    def add_step(self, name: str, fn: StepFn) -> Pipeline:
        self._steps.append((name, fn))
        return self

    async def run(self, initial_input: str) -> list[TaskResult]:
        """Execute all steps sequentially."""
        results: list[TaskResult] = []
        current_input = initial_input

        for step_name, step_fn in self._steps:
            logger.info("Pipeline '%s' - Step: %s", self.name, step_name)
            result = await step_fn(current_input)
            results.append(result)

            if not result.success:
                logger.warning("Step '%s' failed: %s", step_name, result.error)
                break

            current_input = result.output

        return results

    def describe(self) -> str:
        step_names = [name for name, _ in self._steps]
        return f"Pipeline '{self.name}': {' -> '.join(step_names)}"

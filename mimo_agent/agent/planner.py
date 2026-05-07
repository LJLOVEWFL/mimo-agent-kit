"""Planner agent that decomposes tasks into subtasks."""

from __future__ import annotations

import json

from mimo_agent.agent.base import BaseAgent
from mimo_agent.models import Message, Role

PLANNER_PROMPT = """You are a planning agent. Given a complex task, break it down into smaller subtasks.

Respond with a JSON plan:
{
    "analysis": "Your understanding of the task",
    "subtasks": [
        {"id": 1, "description": "First subtask", "depends_on": []},
        {"id": 2, "description": "Second subtask", "depends_on": [1]}
    ]
}

Make subtasks specific and actionable. Use dependencies to indicate execution order."""


class PlannerAgent(BaseAgent):
    """Agent that creates execution plans for complex tasks."""

    def __init__(self, **kwargs) -> None:
        kwargs.setdefault("name", "planner_agent")
        kwargs.setdefault("system_prompt", PLANNER_PROMPT)
        kwargs.setdefault("max_steps", 3)
        super().__init__(**kwargs)

    async def plan(self, task: str) -> list[dict]:
        """Generate a plan without executing it."""
        self.memory.add(Message(role=Role.USER, content=task))
        response = await self._think()
        content = response.content or ""

        # Parse plan
        try:
            data = json.loads(content)
            return data.get("subtasks", [])
        except json.JSONDecodeError:
            # Try extracting JSON from code block
            if "```" in content:
                parts = content.split("```")
                for part in parts[1::2]:
                    cleaned = part.strip()
                    if cleaned.startswith("json"):
                        cleaned = cleaned[4:].strip()
                    try:
                        data = json.loads(cleaned)
                        return data.get("subtasks", [])
                    except json.JSONDecodeError:
                        continue
            return [{"id": 1, "description": task, "depends_on": []}]

    def describe(self) -> str:
        return f"Planner Agent '{self.name}' - decomposes complex tasks into subtasks"

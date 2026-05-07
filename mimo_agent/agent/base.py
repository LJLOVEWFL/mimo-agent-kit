"""Base agent with Think-Act-Observe loop."""

from __future__ import annotations

import json
import logging
import uuid
from abc import ABC, abstractmethod
from typing import Any

from mimo_agent.client import MiMoClient
from mimo_agent.memory.base import BaseMemory
from mimo_agent.memory.buffer import BufferMemory
from mimo_agent.models import Message, Role, AgentStep, TaskResult, Usage
from mimo_agent.tools.registry import ToolRegistry, get_global_registry

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a helpful AI assistant with access to tools.

When you need to use a tool, respond with a JSON object in this exact format:
{"tool": "tool_name", "args": {"param1": "value1"}}

When you have enough information to answer, respond with:
{"final_answer": "your answer here"}

Always think step by step before acting. Use tools when needed, and provide clear final answers."""


class BaseAgent(ABC):
    """Abstract base agent with tool calling and memory support."""

    def __init__(
        self,
        *,
        name: str = "agent",
        client: MiMoClient | None = None,
        tools: ToolRegistry | None = None,
        memory: BaseMemory | None = None,
        system_prompt: str | None = None,
        max_steps: int = 10,
    ) -> None:
        self.name = name
        self.client = client or MiMoClient()
        self.tools = tools or get_global_registry()
        self.memory = memory or BufferMemory()
        self.system_prompt = system_prompt or SYSTEM_PROMPT
        self.max_steps = max_steps
        self._steps: list[AgentStep] = []
        self._usage = Usage()

    @property
    def usage(self) -> Usage:
        return self._usage

    @property
    def steps(self) -> list[AgentStep]:
        return self._steps

    async def run(self, task: str) -> TaskResult:
        """Execute a task through the Think-Act-Observe loop."""
        self._steps = []
        self.memory.add(Message(role=Role.USER, content=task))

        for step_num in range(self.max_steps):
            logger.info("Step %d/%d for agent '%s'", step_num + 1, self.max_steps, self.name)

            response = await self._think()
            if response.usage:
                self._usage.prompt_tokens += response.usage.prompt_tokens
                self._usage.completion_tokens += response.usage.completion_tokens
                self._usage.total_tokens += response.usage.total_tokens

            parsed = self._parse_response(response.content or "")

            if parsed.final_answer:
                step = AgentStep(
                    thought=response.content or "",
                    final_answer=parsed.final_answer,
                )
                self._steps.append(step)
                self.memory.add(Message(role=Role.ASSISTANT, content=parsed.final_answer))
                return TaskResult(
                    task_id=str(uuid.uuid4()),
                    agent_name=self.name,
                    output=parsed.final_answer,
                    steps=self._steps,
                    usage=self._usage,
                    success=True,
                )

            if parsed.action:
                observation = await self._act(parsed.action, parsed.action_input or {})
                step = AgentStep(
                    thought=parsed.thought,
                    action=parsed.action,
                    action_input=parsed.action_input,
                    observation=observation,
                )
                self._steps.append(step)
                self.memory.add(
                    Message(role=Role.ASSISTANT, content=f"Used {parsed.action}: {observation}")
                )
            else:
                self.memory.add(Message(role=Role.ASSISTANT, content=response.content or ""))

        return TaskResult(
            task_id=str(uuid.uuid4()),
            agent_name=self.name,
            output="Max steps reached without a final answer.",
            steps=self._steps,
            usage=self._usage,
            success=False,
            error="Max steps exceeded",
        )

    async def _think(self):
        """Send current conversation to LLM and get response."""
        messages = self._build_messages()
        return await self.client.chat(messages=messages)

    def _build_messages(self) -> list[Message]:
        messages = [Message(role=Role.SYSTEM, content=self.system_prompt)]
        messages.extend(self.memory.get_messages())
        return messages

    async def _act(self, tool_name: str, tool_input: dict[str, Any]) -> str:
        """Execute a tool and return the observation."""
        logger.info("Calling tool: %s(%s)", tool_name, tool_input)
        result = await self.tools.execute(tool_name, **tool_input)
        logger.info("Tool result: %s", result[:200])
        return result

    def _parse_response(self, content: str) -> AgentStep:
        """Parse LLM response into a structured step."""
        content = content.strip()

        # Try JSON format
        try:
            data = json.loads(content)
            if "final_answer" in data:
                return AgentStep(final_answer=data["final_answer"])
            if "tool" in data:
                return AgentStep(
                    thought=content,
                    action=data["tool"],
                    action_input=data.get("args", {}),
                )
        except json.JSONDecodeError:
            pass

        # Try to extract JSON from markdown code block
        if "```" in content:
            parts = content.split("```")
            for part in parts[1::2]:
                cleaned = part.strip()
                if cleaned.startswith("json"):
                    cleaned = cleaned[4:].strip()
                try:
                    data = json.loads(cleaned)
                    if "final_answer" in data:
                        return AgentStep(thought=content, final_answer=data["final_answer"])
                    if "tool" in data:
                        return AgentStep(
                            thought=content,
                            action=data["tool"],
                            action_input=data.get("args", {}),
                        )
                except json.JSONDecodeError:
                    continue

        # Fallback: treat as final answer
        return AgentStep(thought=content, final_answer=content)

    @abstractmethod
    def describe(self) -> str:
        """Return a human-readable description of this agent."""

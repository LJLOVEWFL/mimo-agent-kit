"""ReAct (Reasoning + Acting) agent implementation."""

from __future__ import annotations

from mimo_agent.agent.base import BaseAgent

REACT_PROMPT = """You are a ReAct agent that reasons step by step and takes actions using tools.

For each step, follow this pattern:
1. **Thought**: Reason about what you need to do next
2. **Action**: Use a tool if needed, or provide a final answer

When you need a tool, respond with JSON:
{"tool": "tool_name", "args": {"param": "value"}}

When you have the answer, respond with JSON:
{"final_answer": "your complete answer"}

Think carefully before each action. Use multiple tools if the task requires it."""


class ReActAgent(BaseAgent):
    """Agent implementing the ReAct reasoning paradigm."""

    def __init__(self, **kwargs) -> None:
        kwargs.setdefault("name", "react_agent")
        kwargs.setdefault("system_prompt", REACT_PROMPT)
        super().__init__(**kwargs)

    def describe(self) -> str:
        tools = self.tools.list_tools()
        return (
            f"ReAct Agent '{self.name}' with {len(tools)} tools: "
            f"{', '.join(tools) if tools else 'none'}"
        )

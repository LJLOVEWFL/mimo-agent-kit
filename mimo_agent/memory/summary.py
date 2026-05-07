"""Summary memory that compresses old messages into summaries."""

from __future__ import annotations

from mimo_agent.memory.base import BaseMemory
from mimo_agent.models import Message, Role


class SummaryMemory(BaseMemory):
    """Memory that summarizes older messages to save context space."""

    def __init__(self, max_recent: int = 10, summary_threshold: int = 20) -> None:
        self.max_recent = max_recent
        self.summary_threshold = summary_threshold
        self._messages: list[Message] = []
        self._summaries: list[str] = []

    def add(self, message: Message) -> None:
        self._messages.append(message)
        if len(self._messages) > self.summary_threshold:
            self._compress()

    def _compress(self) -> None:
        """Move older messages into a summary."""
        old_messages = self._messages[: -self.max_recent]
        summary_parts = []
        for msg in old_messages:
            if msg.role in (Role.USER, Role.ASSISTANT):
                summary_parts.append(f"[{msg.role.value}]: {msg.content[:100]}")
        if summary_parts:
            self._summaries.append(" | ".join(summary_parts))
        self._messages = self._messages[-self.max_recent:]

    def get_messages(self) -> list[Message]:
        result: list[Message] = []
        if self._summaries:
            summary_text = "\n".join(self._summaries)
            result.append(
                Message(role=Role.SYSTEM, content=f"Previous conversation summary:\n{summary_text}")
            )
        result.extend(self._messages)
        return result

    def clear(self) -> None:
        self._messages.clear()
        self._summaries.clear()

    @property
    def count(self) -> int:
        return len(self._messages) + len(self._summaries)

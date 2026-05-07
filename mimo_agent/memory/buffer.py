"""Fixed-size buffer memory with sliding window."""

from __future__ import annotations

from mimo_agent.memory.base import BaseMemory
from mimo_agent.models import Message


class BufferMemory(BaseMemory):
    """Memory that keeps the last N messages."""

    def __init__(self, max_messages: int = 50) -> None:
        self.max_messages = max_messages
        self._messages: list[Message] = []

    def add(self, message: Message) -> None:
        self._messages.append(message)
        if len(self._messages) > self.max_messages:
            self._messages = self._messages[-self.max_messages:]

    def get_messages(self) -> list[Message]:
        return list(self._messages)

    def clear(self) -> None:
        self._messages.clear()

    @property
    def count(self) -> int:
        return len(self._messages)

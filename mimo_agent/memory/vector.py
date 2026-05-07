"""Simple vector memory with TF-IDF-like similarity search."""

from __future__ import annotations

import math
from collections import Counter

from mimo_agent.memory.base import BaseMemory
from mimo_agent.models import Message


class VectorMemory(BaseMemory):
    """Memory with semantic retrieval using simple text similarity."""

    def __init__(self, max_messages: int = 200, top_k: int = 10) -> None:
        self.max_messages = max_messages
        self.top_k = top_k
        self._messages: list[Message] = []

    def add(self, message: Message) -> None:
        self._messages.append(message)
        if len(self._messages) > self.max_messages:
            self._messages = self._messages[-self.max_messages:]

    def get_messages(self) -> list[Message]:
        return list(self._messages)

    def search(self, query: str, top_k: int | None = None) -> list[Message]:
        """Retrieve the most relevant messages for a query."""
        k = top_k or self.top_k
        if not self._messages:
            return []

        query_vec = self._tokenize(query)
        scored: list[tuple[float, Message]] = []

        for msg in self._messages:
            msg_vec = self._tokenize(msg.content)
            similarity = self._cosine(query_vec, msg_vec)
            if similarity > 0:
                scored.append((similarity, msg))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [msg for _, msg in scored[:k]]

    @staticmethod
    def _tokenize(text: str) -> Counter:
        words = text.lower().split()
        return Counter(words)

    @staticmethod
    def _cosine(a: Counter, b: Counter) -> float:
        common = set(a.keys()) & set(b.keys())
        if not common:
            return 0.0
        dot = sum(a[k] * b[k] for k in common)
        norm_a = math.sqrt(sum(v * v for v in a.values()))
        norm_b = math.sqrt(sum(v * v for v in b.values()))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)

    def clear(self) -> None:
        self._messages.clear()

    @property
    def count(self) -> int:
        return len(self._messages)

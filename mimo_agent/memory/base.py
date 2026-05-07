"""Base memory interface."""

from __future__ import annotations

from abc import ABC, abstractmethod

from mimo_agent.models import Message


class BaseMemory(ABC):
    """Abstract base class for memory implementations."""

    @abstractmethod
    def add(self, message: Message) -> None:
        """Add a message to memory."""

    @abstractmethod
    def get_messages(self) -> list[Message]:
        """Retrieve all relevant messages."""

    @abstractmethod
    def clear(self) -> None:
        """Clear all stored messages."""

    @property
    @abstractmethod
    def count(self) -> int:
        """Number of messages in memory."""

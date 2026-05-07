"""Tests for the memory system."""

from mimo_agent.memory.buffer import BufferMemory
from mimo_agent.memory.summary import SummaryMemory
from mimo_agent.memory.vector import VectorMemory
from mimo_agent.models import Message, Role


def test_buffer_memory():
    mem = BufferMemory(max_messages=3)
    for i in range(5):
        mem.add(Message(role=Role.USER, content=f"msg {i}"))
    assert mem.count == 3
    messages = mem.get_messages()
    assert messages[0].content == "msg 2"


def test_buffer_memory_clear():
    mem = BufferMemory()
    mem.add(Message(role=Role.USER, content="test"))
    mem.clear()
    assert mem.count == 0


def test_summary_memory():
    mem = SummaryMemory(max_recent=2, summary_threshold=3)
    for i in range(5):
        mem.add(Message(role=Role.USER, content=f"message {i}"))
    messages = mem.get_messages()
    # Should have summary + recent messages
    assert len(messages) > 2


def test_vector_memory_search():
    mem = VectorMemory()
    mem.add(Message(role=Role.USER, content="Python programming language"))
    mem.add(Message(role=Role.USER, content="JavaScript web development"))
    mem.add(Message(role=Role.USER, content="Python machine learning"))

    results = mem.search("Python")
    assert len(results) > 0
    # Python-related messages should rank higher
    assert "Python" in results[0].content

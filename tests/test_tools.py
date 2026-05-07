"""Tests for the tool system."""

import pytest

from mimo_agent.tools.base import BaseTool
from mimo_agent.tools.registry import ToolRegistry


class MockTool(BaseTool):
    name = "mock"
    description = "A mock tool for testing"

    async def run(self, query: str) -> str:
        return f"Result: {query}"


@pytest.mark.asyncio
async def test_tool_execution():
    registry = ToolRegistry()
    tool = MockTool()
    registry.register(tool)

    result = await registry.execute("mock", query="hello")
    assert result == "Result: hello"


@pytest.mark.asyncio
async def test_tool_not_found():
    registry = ToolRegistry()
    result = await registry.execute("nonexistent")
    assert "not found" in result


def test_tool_schema():
    tool = MockTool()
    schema = tool.get_schema()
    assert schema["type"] == "function"
    assert schema["function"]["name"] == "mock"
    assert "query" in schema["function"]["parameters"]["properties"]

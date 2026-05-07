"""Core data models for MiMo Agent Kit."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class Role(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class Message(BaseModel):
    role: Role
    content: str
    name: str | None = None
    tool_call_id: str | None = None
    tool_calls: list[ToolCall] | None = None


class ToolCall(BaseModel):
    id: str
    type: str = "function"
    function: FunctionCall


class FunctionCall(BaseModel):
    name: str
    arguments: str


class ToolDefinition(BaseModel):
    type: str = "function"
    function: FunctionDefinition


class FunctionDefinition(BaseModel):
    name: str
    description: str
    parameters: dict[str, Any]


class Usage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ChatResponse(BaseModel):
    id: str
    model: str
    content: str | None = None
    tool_calls: list[ToolCall] | None = None
    usage: Usage = Field(default_factory=Usage)
    finish_reason: str | None = None


class StreamChunk(BaseModel):
    id: str
    delta: str = ""
    tool_calls: list[ToolCall] | None = None
    finish_reason: str | None = None


class AgentStep(BaseModel):
    thought: str = ""
    action: str | None = None
    action_input: dict[str, Any] | None = None
    observation: str = ""
    final_answer: str | None = None


class TaskResult(BaseModel):
    task_id: str
    agent_name: str
    output: str
    steps: list[AgentStep] = Field(default_factory=list)
    usage: Usage = Field(default_factory=Usage)
    success: bool = True
    error: str | None = None

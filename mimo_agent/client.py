"""Async MiMo API client with streaming, retry, and usage tracking."""

from __future__ import annotations

import asyncio
import json
import logging
import uuid
from typing import AsyncIterator

import httpx

from mimo_agent.config import MiMoConfig
from mimo_agent.models import (
    ChatResponse,
    Message,
    Role,
    StreamChunk,
    ToolCall,
    FunctionCall,
    Usage,
)

logger = logging.getLogger(__name__)


class MiMoClient:
    """Async client for Xiaomi MiMo API (OpenAI-compatible)."""

    def __init__(self, config: MiMoConfig | None = None) -> None:
        self.config = config or MiMoConfig()
        self.config.validate_api_key()
        self._http = httpx.AsyncClient(
            base_url=self.config.base_url,
            headers={
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json",
            },
            timeout=httpx.Timeout(self.config.timeout),
        )
        self._total_usage = Usage()

    @property
    def total_usage(self) -> Usage:
        return self._total_usage

    async def chat(
        self,
        messages: list[Message],
        *,
        model: str | None = None,
        tools: list[dict] | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        stream: bool = False,
    ) -> ChatResponse | AsyncIterator[StreamChunk]:
        payload = self._build_payload(
            messages,
            model=model,
            tools=tools,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream,
        )

        if stream:
            return self._stream_chat(payload)

        for attempt in range(self.config.max_retries):
            try:
                resp = await self._http.post("/chat/completions", json=payload)
                resp.raise_for_status()
                data = resp.json()
                return self._parse_response(data)
            except (httpx.HTTPStatusError, httpx.ConnectError) as e:
                logger.warning("Attempt %d failed: %s", attempt + 1, e)
                if attempt < self.config.max_retries - 1:
                    await asyncio.sleep(2 ** attempt)
                else:
                    raise

    async def _stream_chat(self, payload: dict) -> AsyncIterator[StreamChunk]:
        async with self._http.stream("POST", "/chat/completions", json=payload) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if not line.startswith("data: "):
                    continue
                data_str = line[6:]
                if data_str.strip() == "[DONE]":
                    return
                try:
                    data = json.loads(data_str)
                    yield self._parse_stream_chunk(data)
                except json.JSONDecodeError:
                    continue

    def _build_payload(
        self,
        messages: list[Message],
        *,
        model: str | None,
        tools: list[dict] | None,
        temperature: float | None,
        max_tokens: int | None,
        stream: bool,
    ) -> dict:
        payload: dict = {
            "model": model or self.config.model,
            "messages": [m.model_dump(exclude_none=True) for m in messages],
            "temperature": temperature or self.config.temperature,
            "max_tokens": max_tokens or self.config.max_tokens,
            "stream": stream,
        }
        if tools:
            payload["tools"] = tools
        return payload

    def _parse_response(self, data: dict) -> ChatResponse:
        choice = data["choices"][0]
        msg = choice["message"]
        usage_data = data.get("usage", {})

        tool_calls = None
        if msg.get("tool_calls"):
            tool_calls = [
                ToolCall(
                    id=tc["id"],
                    function=FunctionCall(
                        name=tc["function"]["name"],
                        arguments=tc["function"]["arguments"],
                    ),
                )
                for tc in msg["tool_calls"]
            ]

        usage = Usage(
            prompt_tokens=usage_data.get("prompt_tokens", 0),
            completion_tokens=usage_data.get("completion_tokens", 0),
            total_tokens=usage_data.get("total_tokens", 0),
        )
        self._total_usage.prompt_tokens += usage.prompt_tokens
        self._total_usage.completion_tokens += usage.completion_tokens
        self._total_usage.total_tokens += usage.total_tokens

        return ChatResponse(
            id=data.get("id", str(uuid.uuid4())),
            model=data.get("model", ""),
            content=msg.get("content"),
            tool_calls=tool_calls,
            usage=usage,
            finish_reason=choice.get("finish_reason"),
        )

    def _parse_stream_chunk(self, data: dict) -> StreamChunk:
        delta = data["choices"][0].get("delta", {})
        tool_calls = None
        if delta.get("tool_calls"):
            tool_calls = [
                ToolCall(
                    id=tc.get("id", ""),
                    function=FunctionCall(
                        name=tc.get("function", {}).get("name", ""),
                        arguments=tc.get("function", {}).get("arguments", ""),
                    ),
                )
                for tc in delta["tool_calls"]
            ]
        return StreamChunk(
            id=data.get("id", ""),
            delta=delta.get("content", ""),
            tool_calls=tool_calls,
            finish_reason=data["choices"][0].get("finish_reason"),
        )

    async def close(self) -> None:
        await self._http.aclose()

    async def __aenter__(self) -> MiMoClient:
        return self

    async def __aexit__(self, *args) -> None:
        await self.close()

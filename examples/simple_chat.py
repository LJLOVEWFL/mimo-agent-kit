"""Simple chat example with MiMo Agent Kit."""

import asyncio

from mimo_agent.client import MiMoClient
from mimo_agent.config import load_config
from mimo_agent.models import Message, Role


async def main():
    config = load_config()
    async with MiMoClient(config) as client:
        messages = [
            Message(role=Role.SYSTEM, content="You are a helpful assistant."),
            Message(role=Role.USER, content="Explain what an AI agent is in 3 sentences."),
        ]

        response = await client.chat(messages=messages)
        print(f"Model: {response.model}")
        print(f"Response: {response.content}")
        print(f"Tokens: {response.usage.total_tokens}")


if __name__ == "__main__":
    asyncio.run(main())

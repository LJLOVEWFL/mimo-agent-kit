"""Tool usage example with ReAct agent."""

import asyncio

from mimo_agent.agent.react import ReActAgent
from mimo_agent.client import MiMoClient
from mimo_agent.config import load_config


async def main():
    config = load_config()
    async with MiMoClient(config) as client:
        agent = ReActAgent(client=client)
        print(f"Agent: {agent.describe()}")

        result = await agent.run("Calculate 15 * 23 + 47 and explain the result")
        print(f"\nSuccess: {result.success}")
        print(f"Answer: {result.output}")
        print(f"Steps taken: {len(result.steps)}")
        print(f"Tokens used: {result.usage.total_tokens}")


if __name__ == "__main__":
    asyncio.run(main())

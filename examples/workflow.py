"""Workflow orchestration example with Pipeline."""

import asyncio

from mimo_agent.agent.react import ReActAgent
from mimo_agent.client import MiMoClient
from mimo_agent.config import load_config
from mimo_agent.orchestration.pipeline import Pipeline


async def main():
    config = load_config()
    async with MiMoClient(config) as client:
        agent = ReActAgent(client=client, name="workflow_agent")

        pipeline = Pipeline("research-and-summarize")
        pipeline.add_step("research", agent.run)
        pipeline.add_step("summarize", agent.run)

        print(f"Pipeline: {pipeline.describe()}")

        results = await pipeline.run("What are the key principles of clean code?")
        for i, r in enumerate(results):
            print(f"\nStep {i + 1}: {'OK' if r.success else 'FAIL'}")
            print(f"Output: {r.output[:300]}")


if __name__ == "__main__":
    asyncio.run(main())

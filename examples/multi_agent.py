"""Multi-agent collaboration example."""

import asyncio

from mimo_agent.agent.planner import PlannerAgent
from mimo_agent.agent.executor import ExecutorAgent
from mimo_agent.client import MiMoClient
from mimo_agent.config import load_config


async def main():
    config = load_config()
    async with MiMoClient(config) as client:
        # Step 1: Plan
        planner = PlannerAgent(client=client)
        plan = await planner.plan("Write a Python function to calculate fibonacci numbers and test it")
        print("Plan:")
        for task in plan:
            print(f"  {task['id']}. {task['description']} (depends on: {task.get('depends_on', [])})")

        # Step 2: Execute
        executor = ExecutorAgent(client=client)
        results = await executor.execute_plan(plan)
        print("\nResults:")
        for r in results:
            status = "OK" if r.success else f"FAIL: {r.error}"
            print(f"  Task {r.task_id}: {status}")
            print(f"    Output: {r.output[:200]}")


if __name__ == "__main__":
    asyncio.run(main())

"""DAG-based workflow graph for complex agent orchestration."""

from __future__ import annotations

import logging
from typing import Callable, Awaitable

from mimo_agent.models import TaskResult

logger = logging.getLogger(__name__)

StepFn = Callable[[str], Awaitable[TaskResult]]


class GraphNode:
    """A node in the workflow graph."""

    def __init__(self, name: str, fn: StepFn, condition: Callable[[str], bool] | None = None) -> None:
        self.name = name
        self.fn = fn
        self.condition = condition  # Optional condition to decide whether to run
        self.edges: list[GraphNode] = []

    def connect(self, target: GraphNode) -> GraphNode:
        self.edges.append(target)
        return self


class WorkflowGraph:
    """DAG workflow with conditional branching."""

    def __init__(self, name: str = "workflow") -> None:
        self.name = name
        self._nodes: dict[str, GraphNode] = {}
        self._start: GraphNode | None = None

    def add_node(self, name: str, fn: StepFn, condition: Callable[[str], bool] | None = None) -> GraphNode:
        node = GraphNode(name, fn, condition)
        self._nodes[name] = node
        if self._start is None:
            self._start = node
        return node

    def connect(self, from_name: str, to_name: str) -> WorkflowGraph:
        self._nodes[from_name].connect(self._nodes[to_name])
        return self

    async def run(self, initial_input: str) -> list[TaskResult]:
        """Execute the workflow starting from the start node."""
        if not self._start:
            return []

        results: list[TaskResult] = []
        queue: list[tuple[GraphNode, str]] = [(self._start, initial_input)]
        visited: set[str] = set()

        while queue:
            node, input_data = queue.pop(0)
            if node.name in visited:
                continue
            visited.add(node.name)

            # Check condition
            if node.condition and not node.condition(input_data):
                logger.info("Skipping node '%s' (condition not met)", node.name)
                continue

            logger.info("Executing node '%s'", node.name)
            result = await node.fn(input_data)
            results.append(result)

            # Enqueue next nodes
            for edge in node.edges:
                queue.append((edge, result.output if result.success else input_data))

        return results

    def describe(self) -> str:
        nodes = list(self._nodes.keys())
        edges = []
        for name, node in self._nodes.items():
            for edge in node.edges:
                edges.append(f"{name}->{edge.name}")
        return f"Workflow '{self.name}': nodes={nodes}, edges={edges}"

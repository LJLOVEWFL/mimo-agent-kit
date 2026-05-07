"""Web search tool (stub implementation)."""

from __future__ import annotations

from mimo_agent.tools.base import BaseTool
from mimo_agent.tools.registry import tool


@tool
class WebSearchTool(BaseTool):
    name = "web_search"
    description = "Search the web for information. Returns top results with titles and snippets."

    async def run(self, query: str, num_results: int = 3) -> str:
        # Stub: In production, integrate with a real search API
        # (e.g., Bing, Google, SerpAPI)
        return (
            f"[Web Search Results for: {query}]\n"
            f"1. Result about {query} - Example snippet from a relevant webpage.\n"
            f"2. More information on {query} - Another source with details.\n"
            f"3. {query} overview - Summary from a knowledge base.\n\n"
            f"Note: This is a stub. Connect a real search API for production use."
        )

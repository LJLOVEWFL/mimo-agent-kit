"""Interactive CLI for MiMo Agent Kit."""

from __future__ import annotations

import asyncio
import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt

from mimo_agent.agent.react import ReActAgent
from mimo_agent.client import MiMoClient
from mimo_agent.config import load_config

console = Console()


def print_banner() -> None:
    banner = """[bold cyan]MiMo Agent Kit[/bold cyan]
[dim]An extensible AI Agent framework powered by Xiaomi MiMo API[/dim]

[green]Commands:[/green]
  /help     - Show this help
  /tools    - List available tools
  /usage    - Show token usage
  /clear    - Clear conversation history
  /quit     - Exit"""
    console.print(Panel(banner, border_style="cyan"))


async def interactive_loop() -> None:
    config = load_config()
    async with MiMoClient(config) as client:
        agent = ReActAgent(client=client, name="cli_agent")
        print_banner()

        while True:
            try:
                user_input = Prompt.ask("\n[bold green]You[/bold green]")
            except (KeyboardInterrupt, EOFError):
                console.print("\n[dim]Goodbye![/dim]")
                break

            if not user_input.strip():
                continue

            if user_input.startswith("/"):
                cmd = user_input.strip().lower()
                if cmd in ("/quit", "/exit", "/q"):
                    console.print("[dim]Goodbye![/dim]")
                    break
                elif cmd == "/help":
                    print_banner()
                elif cmd == "/tools":
                    tools = agent.tools.list_tools()
                    console.print(f"[cyan]Available tools ({len(tools)}):[/cyan]")
                    for t in tools:
                        console.print(f"  - {t}")
                elif cmd == "/usage":
                    u = agent.usage
                    console.print(f"[cyan]Token usage:[/cyan]")
                    console.print(f"  Prompt: {u.prompt_tokens}")
                    console.print(f"  Completion: {u.completion_tokens}")
                    console.print(f"  Total: {u.total_tokens}")
                elif cmd == "/clear":
                    agent.memory.clear()
                    console.print("[dim]Conversation cleared.[/dim]")
                else:
                    console.print(f"[red]Unknown command: {cmd}[/red]")
                continue

            with console.status("[bold cyan]Thinking...[/bold cyan]"):
                result = await agent.run(user_input)

            if result.success:
                console.print(Panel(Markdown(result.output), border_style="green"))
            else:
                console.print(Panel(f"[red]{result.error or 'Unknown error'}[/red]", border_style="red"))

            if result.steps:
                console.print(f"[dim]({len(result.steps)} steps)[/dim]")


def app() -> None:
    """Entry point for the CLI."""
    try:
        asyncio.run(interactive_loop())
    except KeyboardInterrupt:
        console.print("\n[dim]Goodbye![/dim]")


if __name__ == "__main__":
    app()

"""Chapter 9 — validate an MCP tool boundary, then run a credentialed agent."""

import asyncio
import sys

from google.adk import Agent
from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from mcp import StdioServerParameters

from adk_demo import MODEL, execute, trace


async def main() -> None:
    params = StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=["-m", "example_mcp_server"],
            env={"BOOK_CATALOG": "local"},
        ),
        timeout=5.0,
    )
    toolset = McpToolset(connection_params=params, tool_filter=["search_books"])
    trace("mcp", "McpToolset lifecycle configured", command=params.server_params.command)
    agent = Agent(
        name="mcp_architect",
        model=MODEL,
        instruction="Explain in one sentence why MCP connections need lifecycle cleanup.",
    )
    result = await execute(agent, "Explain MCP lifecycle management.", app_name="chapter_09")
    await toolset.close()
    assert result["response"]


if __name__ == "__main__":
    asyncio.run(main())

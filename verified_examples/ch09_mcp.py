"""Chapter 9 — validate an MCP tool boundary, then run a credentialed agent."""

import asyncio
import sys
from pathlib import Path

from google.adk import Agent
from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from mcp import StdioServerParameters

from adk_demo import MODEL, execute, trace


async def main() -> None:
    server = Path(__file__).with_name("example_mcp_server.py")
    params = StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=[str(server)],
        ),
        timeout=5.0,
    )
    toolset = McpToolset(connection_params=params, tool_filter=["search_books"])
    try:
        tools = await toolset.get_tools()
        assert [tool.name for tool in tools] == ["search_books"]
        trace(
            "mcp",
            "Local MCP server connected and advertised its tool",
            command=params.server_params.command,
            tools=[tool.name for tool in tools],
        )
        agent = Agent(
            name="mcp_librarian",
            model=MODEL,
            instruction=(
                "You are a book-catalog librarian. Always call search_books for "
                "catalog questions, then answer only from the returned records."
            ),
            tools=[toolset],
        )
        result = await execute(
            agent,
            "Use the catalog to find books about agents.",
            app_name="chapter_09",
        )
        assert result["response"]
    finally:
        await toolset.close()


if __name__ == "__main__":
    asyncio.run(main())

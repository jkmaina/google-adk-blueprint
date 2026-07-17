"""Chapter 7 — let Gemini invoke a typed ADK function tool."""

import asyncio

from google.adk import Agent

from adk_demo import MODEL, execute, trace


def search_catalog(query: str) -> dict:
    """Search the local AI-book catalog for a title containing the query."""
    books = ["Google ADK Blueprint", "OpenAI Agents Blueprint", "ADK-Rust"]
    matches = [title for title in books if query.lower() in title.lower()]
    trace("tool", "search_catalog executed", query=query, matches=matches)
    return {"matches": matches}


async def main() -> None:
    agent = Agent(
        name="catalog_agent",
        model=MODEL,
        instruction="Always call search_catalog, then state the number of matches.",
        tools=[search_catalog],
    )
    result = await execute(agent, "Find books about ADK.", app_name="chapter_07")
    assert result["response"]


if __name__ == "__main__":
    asyncio.run(main())

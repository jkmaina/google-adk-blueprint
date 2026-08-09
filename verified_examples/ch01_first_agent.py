"""Chapter 1 — execute a real API-key-backed Google ADK agent."""

import asyncio

from google.adk import Agent

from adk_demo import MODEL, execute, trace


async def main() -> None:
    root_agent = Agent(
        name="reading_guide",
        model=MODEL,
        description="Answers questions about the current chapter.",
        instruction=(
            "You teach Google's Agent Development Kit for building AI agents. "
            "Reply in one sentence and mention Google ADK 2.6.3."
        ),
    )
    trace("configure", "LLM agent validated", name=root_agent.name, model=MODEL)
    result = await execute(
        root_agent, "What AI systems does Agent Development Kit help me build?", app_name="chapter_01"
    )
    assert result["response"]


if __name__ == "__main__":
    asyncio.run(main())

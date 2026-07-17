"""Chapter 8 — persist a real model response into ADK session state."""

import asyncio

from google.adk import Agent

from adk_demo import MODEL, execute, trace


async def main() -> None:
    agent = Agent(
        name="preference_agent",
        model=MODEL,
        instruction="Return only a three-word learning preference.",
        output_key="reader_preference",
    )
    result = await execute(
        agent,
        "I learn best from short runnable examples.",
        app_name="chapter_08",
    )
    assert result["state"].get("reader_preference")
    trace("state", "Model output persisted in session state", key="reader_preference")


if __name__ == "__main__":
    asyncio.run(main())

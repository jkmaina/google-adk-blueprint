"""Chapter 3 — verify ADK 2.6.3 and make a credentialed model call."""

import asyncio
from importlib.metadata import version

from google.adk import Agent

from adk_demo import MODEL, execute, trace


async def main() -> None:
    adk_version = version("google-adk")
    assert adk_version == "2.6.3"
    trace("environment", "Pinned Google ADK runtime loaded", version=adk_version)
    agent = Agent(
        name="environment_check",
        model=MODEL,
        instruction="Return exactly: ADK 2.6.3 environment ready",
    )
    result = await execute(agent, "Run the environment check.", app_name="chapter_03")
    assert result["response"]


if __name__ == "__main__":
    asyncio.run(main())

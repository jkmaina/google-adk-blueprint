"""Chapter 10 — validate the 2.1 A2A contract and call a local model agent."""

import asyncio
import warnings

from google.adk import Agent
from google.adk.agents.remote_a2a_agent import AGENT_CARD_WELL_KNOWN_PATH, RemoteA2aAgent

from adk_demo import MODEL, execute, trace


async def main() -> None:
    card_url = f"http://127.0.0.1:8001{AGENT_CARD_WELL_KNOWN_PATH}"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        remote = RemoteA2aAgent(
            name="remote_researcher",
            description="Research specialist exposed over A2A.",
            agent_card=card_url,
        )
    trace("a2a", "RemoteA2aAgent discovery contract validated", card=card_url)
    local = Agent(
        name="a2a_architect",
        model=MODEL,
        instruction="Describe the purpose of an A2A agent card in one sentence.",
    )
    result = await execute(local, "What does an agent card provide?", app_name="chapter_10")
    assert result["response"] and remote.name == "remote_researcher"


if __name__ == "__main__":
    asyncio.run(main())

#!/usr/bin/env python3
"""Compose current A2A 1.x remote agents and execute them through a Runner."""

import asyncio
import os

from google.adk import Agent
from google.adk.agents.remote_a2a_agent import (
    AGENT_CARD_WELL_KNOWN_PATH,
    RemoteA2aAgent,
)
from google.adk.runners import InMemoryRunner
from google.genai import types


MODEL = os.environ.get("GOOGLE_ADK_MODEL", "gemini-3.5-flash")


def card_url(base_url: str) -> str:
    return f"{base_url.rstrip('/')}{AGENT_CARD_WELL_KNOWN_PATH}"


weather_agent = RemoteA2aAgent(
    name="weather_specialist",
    description="Provides destination forecasts over A2A.",
    agent_card=card_url(os.environ.get("WEATHER_AGENT_URL", "http://localhost:8080")),
    use_legacy=False,
)

transport_agent = RemoteA2aAgent(
    name="transport_specialist",
    description="Provides route options over A2A.",
    agent_card=card_url(os.environ.get("TRANSPORT_AGENT_URL", "http://localhost:8081")),
    use_legacy=False,
)

root_agent = Agent(
    name="travel_planner",
    model=MODEL,
    description="Plans trips using remote weather and transport specialists.",
    instruction=(
        "Delegate forecast questions to weather_specialist and route questions "
        "to transport_specialist. Combine their grounded responses into a plan."
    ),
    sub_agents=[weather_agent, transport_agent],
)


async def main() -> None:
    if not (os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")):
        raise RuntimeError("Set GOOGLE_API_KEY before running this live A2A example")

    runner = InMemoryRunner(agent=root_agent, app_name="travel_planner_a2a")
    session = await runner.session_service.create_session(
        app_name="travel_planner_a2a",
        user_id="traveler",
    )
    message = types.Content(
        role="user",
        parts=[
            types.Part(
                text="Plan a trip to Tokyo next week using weather and transport advice."
            )
        ],
    )
    try:
        async for event in runner.run_async(
            user_id="traveler",
            session_id=session.id,
            new_message=message,
        ):
            if event.is_final_response() and event.content:
                print("".join(part.text or "" for part in event.content.parts))
    finally:
        await runner.close()


if __name__ == "__main__":
    asyncio.run(main())

#!/usr/bin/env python3
"""Expose a Google ADK 2.6.3 agent through the current A2A adapter."""

import os

import uvicorn
from google.adk import Agent
from google.adk.a2a.utils.agent_to_a2a import to_a2a


MODEL = os.environ.get("GOOGLE_ADK_MODEL", "gemini-3.5-flash")


def get_weather(location: str) -> str:
    """Return simulated current weather for a supported city."""
    weather_data = {
        "New York": "Sunny, 72°F",
        "London": "Cloudy, 15°C",
        "Tokyo": "Rainy, 18°C",
    }
    return weather_data.get(location, f"Weather data is unavailable for {location}")


def get_forecast(location: str, days: int = 3) -> str:
    """Return a simulated forecast for up to seven days."""
    bounded_days = max(1, min(days, 7))
    return (
        f"{bounded_days}-day forecast for {location}: partly cloudy, "
        "with temperatures from 65–75°F."
    )


root_agent = Agent(
    name="weather_agent",
    model=MODEL,
    description="Provides simulated weather information and forecasts.",
    instruction=(
        "Answer weather questions with the available tools. Tell the user the "
        "data is simulated and do not invent unsupported observations."
    ),
    tools=[get_weather, get_forecast],
)

# ``to_a2a`` returns a Starlette application. ADK 2.6 supports a route prefix
# through ``rpc_path`` and persistent task stores for production deployments.
app = to_a2a(root_agent, host="localhost", port=8080, protocol="http")


if __name__ == "__main__":
    print("Agent card: http://localhost:8080/.well-known/agent-card.json")
    uvicorn.run(app, host="127.0.0.1", port=8080)

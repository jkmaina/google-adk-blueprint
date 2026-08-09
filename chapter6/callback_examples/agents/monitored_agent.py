# agents/monitored_agent.py
"""Agent with comprehensive logging callbacks."""

from callbacks.logging_callbacks import (
    after_agent_logging,
    after_model_logging,
    after_tool_logging,
    before_agent_logging,
    before_model_logging,
    before_tool_logging,
)
from google.adk.agents import LlmAgent


def get_weather(city: str) -> dict:
    """Simple weather tool for demonstration."""
    weather_data = {
        "Tokyo": {"temp": 22, "conditions": "sunny"},
        "London": {"temp": 15, "conditions": "cloudy"},
        "New York": {"temp": 18, "conditions": "rainy"},
        "Paris": {"temp": 20, "conditions": "partly cloudy"}
    }
    
    return {
        "status": "success",
        "city": city,
        "temperature": weather_data.get(city, {}).get("temp", "unknown"),
        "conditions": weather_data.get(city, {}).get("conditions", "unknown")
    }

def create_monitored_agent() -> LlmAgent:
    """Create agent with comprehensive logging."""
    return LlmAgent(
        name="monitored_weather_agent",
        model="gemini-3.5-flash",
        instruction="You are a weather assistant. Use the get_weather tool to provide weather information.",
        tools=[get_weather],
        
        # Add all logging callbacks
        before_agent_callback=before_agent_logging,
        after_agent_callback=after_agent_logging,
        before_model_callback=before_model_logging,
        after_model_callback=after_model_logging,
        before_tool_callback=before_tool_logging,
        after_tool_callback=after_tool_logging
    )

root_agent = create_monitored_agent()

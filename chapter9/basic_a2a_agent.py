#!/usr/bin/env python3
"""
Basic A2A Agent Example - Chapter 9
Demonstrates simple agent exposure using to_a2a() function
"""

from adk import Agent
import asyncio

class WeatherAgent(Agent):
    """Simple weather information agent for A2A demonstration"""
    
    def __init__(self):
        super().__init__(
            name="weather_agent",
            description="Provides weather information and forecasts"
        )
    
    async def get_weather(self, location: str) -> str:
        """Get current weather for a location"""
        # Simulated weather data
        weather_data = {
            "New York": "Sunny, 72°F",
            "London": "Cloudy, 15°C", 
            "Tokyo": "Rainy, 18°C"
        }
        return weather_data.get(location, f"Weather data not available for {location}")
    
    async def get_forecast(self, location: str, days: int = 3) -> str:
        """Get weather forecast for specified days"""
        return f"{days}-day forecast for {location}: Partly cloudy with temperatures ranging 65-75°F"

async def main():
    # Create and configure the weather agent
    agent = WeatherAgent()
    
    # Expose agent via A2A protocol
    a2a_server = agent.to_a2a(
        host="0.0.0.0",
        port=8080,
        title="Weather Information Agent",
        description="Provides current weather and forecast data",
        version="1.0.0"
    )
    
    print("Weather Agent A2A server starting...")
    print("Agent card available at: http://localhost:8080/.well-known/agent.json")
    print("Press Ctrl+C to stop")
    
    try:
        await a2a_server.start()
    except KeyboardInterrupt:
        print("\nShutting down Weather Agent...")
        await a2a_server.stop()

if __name__ == "__main__":
    asyncio.run(main())

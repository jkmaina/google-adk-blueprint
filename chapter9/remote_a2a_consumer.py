#!/usr/bin/env python3
"""
Remote A2A Consumer Example - Chapter 9
Demonstrates consuming remote A2A agents using RemoteA2aAgent
"""

from adk import Agent, RemoteA2aAgent
import asyncio

class TravelPlannerAgent(Agent):
    """Travel planner that uses remote weather and transport agents"""
    
    def __init__(self):
        super().__init__(
            name="travel_planner",
            description="Plans travel itineraries using remote agent services"
        )
        
        # Configure remote A2A agents
        self.weather_agent = RemoteA2aAgent(
            url="http://weather-service:8080",
            timeout=30,
            retry_attempts=3
        )
        
        self.transport_agent = RemoteA2aAgent(
            url="http://transport-service:8081",
            timeout=30,
            retry_attempts=3
        )
    
    async def plan_trip(self, destination: str, departure_date: str) -> dict:
        """Create comprehensive travel plan using remote agents"""
        try:
            # Get weather information
            weather_info = await self.weather_agent.invoke(
                "get_forecast",
                location=destination,
                days=7
            )
            
            # Get transport options
            transport_options = await self.transport_agent.invoke(
                "find_routes",
                destination=destination,
                date=departure_date
            )
            
            return {
                "destination": destination,
                "departure_date": departure_date,
                "weather_forecast": weather_info,
                "transport_options": transport_options,
                "recommendations": self._generate_recommendations(weather_info, transport_options)
            }
            
        except Exception as e:
            return {
                "error": f"Failed to plan trip: {str(e)}",
                "destination": destination,
                "status": "planning_failed"
            }
    
    def _generate_recommendations(self, weather: str, transport: str) -> list:
        """Generate travel recommendations based on weather and transport"""
        recommendations = []
        
        if "rainy" in weather.lower():
            recommendations.append("Pack umbrella and waterproof clothing")
        
        if "sunny" in weather.lower():
            recommendations.append("Don't forget sunscreen and sunglasses")
            
        if "flight" in transport.lower():
            recommendations.append("Arrive at airport 2 hours early")
            
        return recommendations

async def main():
    # Create travel planner agent
    planner = TravelPlannerAgent()
    
    print("Travel Planner Agent - Remote A2A Consumer Example")
    print("=" * 50)
    
    # Test trip planning with remote agents
    destinations = ["Paris", "Tokyo", "New York"]
    
    for destination in destinations:
        print(f"\nPlanning trip to {destination}...")
        
        trip_plan = await planner.plan_trip(
            destination=destination,
            departure_date="2024-06-15"
        )
        
        print(f"Trip Plan: {trip_plan}")
    
    # Demonstrate agent health checking
    print("\nChecking remote agent health...")
    
    weather_health = await planner.weather_agent.health_check()
    transport_health = await planner.transport_agent.health_check()
    
    print(f"Weather Agent Health: {weather_health}")
    print(f"Transport Agent Health: {transport_health}")

if __name__ == "__main__":
    asyncio.run(main())

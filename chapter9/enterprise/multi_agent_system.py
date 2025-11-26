#!/usr/bin/env python3
"""
Enterprise Multi-Agent System - Chapter 9
Demonstrates complex A2A orchestration with multiple specialized agents
"""

import asyncio
import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from adk import Agent, RemoteA2aAgent

@dataclass
class BookingRequest:
    """Travel booking request structure"""
    customer_id: str
    destination: str
    departure_date: str
    return_date: str
    passengers: int
    budget: float
    preferences: Dict[str, Any]

@dataclass
class BookingResult:
    """Complete booking result"""
    booking_id: str
    customer_id: str
    flights: List[Dict[str, Any]]
    hotels: List[Dict[str, Any]]
    activities: List[Dict[str, Any]]
    total_cost: float
    weather_forecast: str
    status: str
    created_at: str

class WeatherAgent(Agent):
    """Specialized weather information agent"""
    
    def __init__(self):
        super().__init__(
            name="weather_agent",
            description="Provides weather forecasts and travel advisories"
        )
    
    async def get_travel_weather(self, destination: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """Get weather forecast for travel period"""
        # Simulate weather API call
        await asyncio.sleep(0.1)
        
        weather_conditions = ["sunny", "partly cloudy", "rainy", "cloudy"]
        import random
        condition = random.choice(weather_conditions)
        
        return {
            "destination": destination,
            "period": f"{start_date} to {end_date}",
            "forecast": f"Mostly {condition} with temperatures 20-25°C",
            "travel_advisory": "Good conditions for travel" if condition != "rainy" else "Pack rain gear",
            "confidence": 0.85
        }

class FlightAgent(Agent):
    """Flight booking and search agent"""
    
    def __init__(self):
        super().__init__(
            name="flight_agent", 
            description="Handles flight searches and bookings"
        )
    
    async def search_flights(self, origin: str, destination: str, departure_date: str, 
                           return_date: str, passengers: int, budget: float) -> List[Dict[str, Any]]:
        """Search for available flights"""
        await asyncio.sleep(0.2)
        
        # Simulate flight search results
        flights = [
            {
                "flight_id": "FL001",
                "airline": "SkyLine Airways",
                "departure": f"{origin} {departure_date} 08:00",
                "arrival": f"{destination} {departure_date} 14:00",
                "price": budget * 0.4,
                "class": "Economy"
            },
            {
                "flight_id": "FL002", 
                "airline": "Premium Air",
                "departure": f"{origin} {departure_date} 10:30",
                "arrival": f"{destination} {departure_date} 16:30",
                "price": budget * 0.6,
                "class": "Business"
            }
        ]
        
        return [f for f in flights if f["price"] <= budget * 0.7]  # Leave budget for other expenses
    
    async def book_flight(self, flight_id: str, passenger_details: Dict[str, Any]) -> Dict[str, Any]:
        """Book a specific flight"""
        await asyncio.sleep(0.3)
        
        return {
            "booking_reference": f"BK{flight_id}{datetime.now().strftime('%Y%m%d')}",
            "flight_id": flight_id,
            "status": "confirmed",
            "passenger_details": passenger_details,
            "booking_time": datetime.utcnow().isoformat()
        }

class HotelAgent(Agent):
    """Hotel booking and search agent"""
    
    def __init__(self):
        super().__init__(
            name="hotel_agent",
            description="Handles hotel searches and reservations"
        )
    
    async def search_hotels(self, destination: str, check_in: str, check_out: str, 
                          guests: int, budget_per_night: float) -> List[Dict[str, Any]]:
        """Search for available hotels"""
        await asyncio.sleep(0.15)
        
        hotels = [
            {
                "hotel_id": "HT001",
                "name": "Grand Plaza Hotel",
                "location": f"Downtown {destination}",
                "price_per_night": budget_per_night * 0.8,
                "rating": 4.5,
                "amenities": ["WiFi", "Pool", "Gym"]
            },
            {
                "hotel_id": "HT002",
                "name": "Budget Inn",
                "location": f"Airport {destination}",
                "price_per_night": budget_per_night * 0.5,
                "rating": 3.5,
                "amenities": ["WiFi", "Parking"]
            }
        ]
        
        return [h for h in hotels if h["price_per_night"] <= budget_per_night]
    
    async def book_hotel(self, hotel_id: str, guest_details: Dict[str, Any], 
                        check_in: str, check_out: str) -> Dict[str, Any]:
        """Book a hotel room"""
        await asyncio.sleep(0.2)
        
        return {
            "reservation_id": f"RES{hotel_id}{datetime.now().strftime('%Y%m%d')}",
            "hotel_id": hotel_id,
            "check_in": check_in,
            "check_out": check_out,
            "guest_details": guest_details,
            "status": "confirmed"
        }

class ActivityAgent(Agent):
    """Local activities and experiences agent"""
    
    def __init__(self):
        super().__init__(
            name="activity_agent",
            description="Recommends and books local activities and experiences"
        )
    
    async def recommend_activities(self, destination: str, interests: List[str], 
                                 budget: float, duration_days: int) -> List[Dict[str, Any]]:
        """Recommend activities based on interests and budget"""
        await asyncio.sleep(0.1)
        
        all_activities = {
            "culture": [
                {"name": "Museum Tour", "price": 25, "duration": "3 hours"},
                {"name": "Historical Walking Tour", "price": 15, "duration": "2 hours"}
            ],
            "adventure": [
                {"name": "City Bike Tour", "price": 35, "duration": "4 hours"},
                {"name": "Hiking Excursion", "price": 45, "duration": "6 hours"}
            ],
            "food": [
                {"name": "Food Market Tour", "price": 30, "duration": "3 hours"},
                {"name": "Cooking Class", "price": 60, "duration": "4 hours"}
            ]
        }
        
        recommended = []
        for interest in interests:
            if interest in all_activities:
                for activity in all_activities[interest]:
                    if activity["price"] <= budget / duration_days:
                        recommended.append({
                            **activity,
                            "category": interest,
                            "destination": destination
                        })
        
        return recommended[:3]  # Limit to top 3 recommendations

class TravelOrchestratorAgent(Agent):
    """Main orchestrator for the travel booking system"""
    
    def __init__(self):
        super().__init__(
            name="travel_orchestrator",
            description="Orchestrates complex travel bookings using multiple specialized agents"
        )
        
        # Initialize sub-agents (local agents)
        self.weather_agent = WeatherAgent()
        self.flight_agent = FlightAgent()
        self.hotel_agent = HotelAgent()
        self.activity_agent = ActivityAgent()
        
        # Initialize remote A2A agents (simulated external services)
        self.payment_agent = RemoteA2aAgent("http://payment-service:8080")
        self.notification_agent = RemoteA2aAgent("http://notification-service:8081")
        self.loyalty_agent = RemoteA2aAgent("http://loyalty-service:8082")
    
    async def process_booking_request(self, request: BookingRequest) -> BookingResult:
        """Process complete travel booking request"""
        print(f"Processing booking request for customer {request.customer_id}")
        
        try:
            # Step 1: Get weather forecast
            print("1. Getting weather forecast...")
            weather_info = await self.weather_agent.get_travel_weather(
                request.destination,
                request.departure_date,
                request.return_date
            )
            
            # Step 2: Search and book flights
            print("2. Searching flights...")
            available_flights = await self.flight_agent.search_flights(
                origin="Home City",  # Would be determined from customer profile
                destination=request.destination,
                departure_date=request.departure_date,
                return_date=request.return_date,
                passengers=request.passengers,
                budget=request.budget
            )
            
            if not available_flights:
                raise ValueError("No flights available within budget")
            
            # Book the best flight
            selected_flight = available_flights[0]  # Simple selection logic
            flight_booking = await self.flight_agent.book_flight(
                selected_flight["flight_id"],
                {"customer_id": request.customer_id, "passengers": request.passengers}
            )
            
            # Step 3: Search and book hotels
            print("3. Searching hotels...")
            nights = (datetime.strptime(request.return_date, "%Y-%m-%d") - 
                     datetime.strptime(request.departure_date, "%Y-%m-%d")).days
            
            hotel_budget_per_night = (request.budget - selected_flight["price"]) / nights * 0.6
            
            available_hotels = await self.hotel_agent.search_hotels(
                request.destination,
                request.departure_date,
                request.return_date,
                request.passengers,
                hotel_budget_per_night
            )
            
            hotel_booking = None
            if available_hotels:
                selected_hotel = available_hotels[0]
                hotel_booking = await self.hotel_agent.book_hotel(
                    selected_hotel["hotel_id"],
                    {"customer_id": request.customer_id, "guests": request.passengers},
                    request.departure_date,
                    request.return_date
                )
            
            # Step 4: Recommend activities
            print("4. Recommending activities...")
            remaining_budget = request.budget - selected_flight["price"]
            if hotel_booking:
                remaining_budget -= selected_hotel["price_per_night"] * nights
            
            activities = await self.activity_agent.recommend_activities(
                request.destination,
                request.preferences.get("interests", ["culture"]),
                remaining_budget * 0.3,  # 30% of remaining budget for activities
                nights
            )
            
            # Step 5: Process payment (remote agent)
            print("5. Processing payment...")
            total_cost = selected_flight["price"]
            if hotel_booking:
                total_cost += selected_hotel["price_per_night"] * nights
            
            try:
                payment_result = await self.payment_agent.invoke(
                    "process_payment",
                    customer_id=request.customer_id,
                    amount=total_cost,
                    description=f"Travel booking to {request.destination}"
                )
            except Exception as e:
                print(f"Payment processing failed: {e}")
                payment_result = {"status": "failed", "error": str(e)}
            
            # Step 6: Update loyalty points (remote agent)
            print("6. Updating loyalty points...")
            try:
                loyalty_update = await self.loyalty_agent.invoke(
                    "add_points",
                    customer_id=request.customer_id,
                    points=int(total_cost / 10),  # 1 point per $10 spent
                    transaction_type="travel_booking"
                )
            except Exception as e:
                print(f"Loyalty update failed: {e}")
                loyalty_update = {"status": "failed", "error": str(e)}
            
            # Step 7: Send confirmation (remote agent)
            print("7. Sending confirmation...")
            try:
                notification_result = await self.notification_agent.invoke(
                    "send_booking_confirmation",
                    customer_id=request.customer_id,
                    booking_details={
                        "destination": request.destination,
                        "departure": request.departure_date,
                        "return": request.return_date,
                        "total_cost": total_cost
                    }
                )
            except Exception as e:
                print(f"Notification failed: {e}")
                notification_result = {"status": "failed", "error": str(e)}
            
            # Create booking result
            booking_id = f"BK{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            result = BookingResult(
                booking_id=booking_id,
                customer_id=request.customer_id,
                flights=[{**selected_flight, "booking": flight_booking}],
                hotels=[{**selected_hotel, "booking": hotel_booking}] if hotel_booking else [],
                activities=activities,
                total_cost=total_cost,
                weather_forecast=weather_info["forecast"],
                status="confirmed" if payment_result.get("status") == "success" else "pending",
                created_at=datetime.utcnow().isoformat()
            )
            
            print(f"Booking completed successfully: {booking_id}")
            return result
            
        except Exception as e:
            print(f"Booking failed: {e}")
            raise

async def simulate_external_services():
    """Simulate external A2A services for testing"""
    
    class MockPaymentService:
        async def process_payment(self, customer_id: str, amount: float, description: str):
            await asyncio.sleep(0.1)
            return {
                "status": "success",
                "transaction_id": f"TXN{datetime.now().strftime('%Y%m%d%H%M%S')}",
                "amount": amount,
                "customer_id": customer_id
            }
    
    class MockLoyaltyService:
        async def add_points(self, customer_id: str, points: int, transaction_type: str):
            await asyncio.sleep(0.05)
            return {
                "status": "success",
                "points_added": points,
                "total_points": points + 1500,  # Simulate existing points
                "customer_id": customer_id
            }
    
    class MockNotificationService:
        async def send_booking_confirmation(self, customer_id: str, booking_details: Dict[str, Any]):
            await asyncio.sleep(0.05)
            return {
                "status": "success",
                "message_id": f"MSG{datetime.now().strftime('%Y%m%d%H%M%S')}",
                "customer_id": customer_id,
                "sent_at": datetime.utcnow().isoformat()
            }
    
    # In a real implementation, these would be separate A2A services
    return {
        "payment": MockPaymentService(),
        "loyalty": MockLoyaltyService(),
        "notification": MockNotificationService()
    }

async def main():
    """Demonstrate enterprise multi-agent system"""
    print("Enterprise Multi-Agent Travel Booking System")
    print("=" * 45)
    
    # Initialize the orchestrator
    orchestrator = TravelOrchestratorAgent()
    
    # Simulate external services
    external_services = await simulate_external_services()
    
    # Override remote agents with mock services for demo
    orchestrator.payment_agent.invoke = external_services["payment"].process_payment
    orchestrator.loyalty_agent.invoke = external_services["loyalty"].add_points
    orchestrator.notification_agent.invoke = external_services["notification"].send_booking_confirmation
    
    # Create sample booking requests
    booking_requests = [
        BookingRequest(
            customer_id="CUST001",
            destination="Paris",
            departure_date="2024-07-15",
            return_date="2024-07-22",
            passengers=2,
            budget=3000.0,
            preferences={"interests": ["culture", "food"], "accommodation": "hotel"}
        ),
        BookingRequest(
            customer_id="CUST002", 
            destination="Tokyo",
            departure_date="2024-08-10",
            return_date="2024-08-17",
            passengers=1,
            budget=2500.0,
            preferences={"interests": ["adventure", "culture"], "accommodation": "hotel"}
        )
    ]
    
    # Process booking requests
    for i, request in enumerate(booking_requests, 1):
        print(f"\n{'='*20} Booking Request {i} {'='*20}")
        print(f"Customer: {request.customer_id}")
        print(f"Destination: {request.destination}")
        print(f"Travel Dates: {request.departure_date} to {request.return_date}")
        print(f"Budget: ${request.budget}")
        
        try:
            result = await orchestrator.process_booking_request(request)
            
            print(f"\n✅ Booking Successful!")
            print(f"Booking ID: {result.booking_id}")
            print(f"Total Cost: ${result.total_cost}")
            print(f"Status: {result.status}")
            print(f"Weather Forecast: {result.weather_forecast}")
            
            # Show detailed results
            print(f"\nFlight Details: {len(result.flights)} flight(s) booked")
            print(f"Hotel Details: {len(result.hotels)} hotel(s) booked")
            print(f"Activities: {len(result.activities)} activities recommended")
            
        except Exception as e:
            print(f"\n❌ Booking Failed: {e}")
        
        print("\n" + "="*60)
        await asyncio.sleep(1)  # Brief pause between bookings

if __name__ == "__main__":
    asyncio.run(main())

#!/usr/bin/env python3
"""
Circuit Breaker and Resilience Patterns - Chapter 9
Demonstrates fault tolerance patterns for A2A agent communication
"""

import asyncio
import time
import random
from enum import Enum
from typing import Any, Callable, Optional, Dict
from dataclasses import dataclass

class CircuitState(Enum):
    """Circuit breaker states"""
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failing, blocking requests
    HALF_OPEN = "half_open"  # Testing if service recovered

@dataclass
class CircuitBreakerConfig:
    """Configuration for circuit breaker"""
    failure_threshold: int = 5
    recovery_timeout: float = 60.0
    success_threshold: int = 3
    timeout: float = 30.0

class CircuitBreaker:
    """Circuit breaker implementation for A2A calls"""
    
    def __init__(self, config: CircuitBreakerConfig):
        self.config = config
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.next_attempt_time = None
    
    async def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker protection"""
        
        # Check if circuit is open and recovery time hasn't passed
        if self.state == CircuitState.OPEN:
            if time.time() < self.next_attempt_time:
                raise Exception("Circuit breaker is OPEN - service unavailable")
            else:
                # Move to half-open state for testing
                self.state = CircuitState.HALF_OPEN
                self.success_count = 0
        
        try:
            # Execute the function with timeout
            result = await asyncio.wait_for(
                func(*args, **kwargs),
                timeout=self.config.timeout
            )
            
            # Handle success
            await self._on_success()
            return result
            
        except Exception as e:
            # Handle failure
            await self._on_failure()
            raise
    
    async def _on_success(self):
        """Handle successful call"""
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            
            # If enough successes, close the circuit
            if self.success_count >= self.config.success_threshold:
                self.state = CircuitState.CLOSED
                self.failure_count = 0
                self.success_count = 0
        
        elif self.state == CircuitState.CLOSED:
            # Reset failure count on success
            self.failure_count = 0
    
    async def _on_failure(self):
        """Handle failed call"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        # Open circuit if failure threshold reached
        if self.failure_count >= self.config.failure_threshold:
            self.state = CircuitState.OPEN
            self.next_attempt_time = time.time() + self.config.recovery_timeout
    
    def get_state(self) -> Dict[str, Any]:
        """Get current circuit breaker state"""
        return {
            "state": self.state.value,
            "failure_count": self.failure_count,
            "success_count": self.success_count,
            "last_failure_time": self.last_failure_time,
            "next_attempt_time": self.next_attempt_time
        }

class ResilientRemoteAgent:
    """Resilience wrapper around an A2A transport call.

    ``RemoteA2aAgent`` is an ADK graph node in current releases, not a direct
    RPC client with an ``invoke`` method. Production code should inject a
    Runner-backed or A2A-SDK transport callable here.
    """
    
    def __init__(self, agent_url: str, fallback_agent_url: Optional[str] = None):
        self.primary_agent_url = agent_url
        self.fallback_agent_url = fallback_agent_url
        self.primary_call: Optional[Callable[..., Any]] = None
        self.fallback_call: Optional[Callable[..., Any]] = None
        
        # Circuit breaker for primary agent
        self.circuit_breaker = CircuitBreaker(CircuitBreakerConfig(
            failure_threshold=3,
            recovery_timeout=30.0,
            success_threshold=2
        ))
        
        # Retry configuration
        self.max_retries = 3
        self.retry_delay = 1.0
        self.backoff_multiplier = 2.0
    
    async def call_with_resilience(self, method: str, **kwargs) -> Any:
        """Call remote agent with full resilience patterns"""
        
        # Try primary agent with circuit breaker
        try:
            return await self.circuit_breaker.call(
                self._call_primary_agent,
                method,
                **kwargs
            )
        
        except Exception as primary_error:
            print(f"Primary agent failed: {primary_error}")
            
            # Try fallback agent if available
            if self.fallback_call:
                try:
                    return await self._call_with_retry(
                        self.fallback_call,
                        method,
                        **kwargs
                    )
                except Exception as fallback_error:
                    print(f"Fallback agent also failed: {fallback_error}")
            
            # If all else fails, try cached response or default
            return await self._get_cached_or_default_response(method, **kwargs)
    
    async def _call_primary_agent(self, method: str, **kwargs) -> Any:
        """Call primary agent"""
        if self.primary_call is None:
            raise RuntimeError("No primary A2A transport has been configured")
        return await self.primary_call(method, **kwargs)
    
    async def _call_with_retry(self, func: Callable, *args, **kwargs) -> Any:
        """Call function with exponential backoff retry"""
        last_exception = None
        delay = self.retry_delay
        
        for attempt in range(self.max_retries + 1):
            try:
                return await func(*args, **kwargs)
            
            except Exception as e:
                last_exception = e
                
                if attempt < self.max_retries:
                    print(f"Attempt {attempt + 1} failed, retrying in {delay}s...")
                    await asyncio.sleep(delay)
                    delay *= self.backoff_multiplier
                else:
                    print(f"All {self.max_retries + 1} attempts failed")
        
        raise last_exception
    
    async def _get_cached_or_default_response(self, method: str, **kwargs) -> Any:
        """Return cached response or sensible default"""
        # Simulate cache lookup
        cache_key = f"{method}:{hash(str(kwargs))}"
        
        # In real implementation, check actual cache
        cached_response = None
        
        if cached_response:
            print(f"Returning cached response for {method}")
            return cached_response
        
        # Return default response based on method
        defaults = {
            "get_weather": "Weather data temporarily unavailable",
            "get_forecast": "Forecast data temporarily unavailable",
            "find_routes": "Route information temporarily unavailable"
        }
        
        default_response = defaults.get(method, "Service temporarily unavailable")
        print(f"Returning default response: {default_response}")
        return default_response
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get health status including circuit breaker state"""
        return {
            "primary_agent_url": self.primary_agent_url,
            "fallback_agent_url": self.fallback_agent_url,
            "circuit_breaker": self.circuit_breaker.get_state(),
            "retry_config": {
                "max_retries": self.max_retries,
                "retry_delay": self.retry_delay,
                "backoff_multiplier": self.backoff_multiplier
            }
        }

class UnreliableWeatherService:
    """Simulates an unreliable weather service for testing"""
    
    def __init__(self, failure_rate: float = 0.3):
        self.failure_rate = failure_rate
        self.call_count = 0
    
    async def get_weather(self, location: str) -> str:
        """Simulated weather service with random failures"""
        self.call_count += 1
        
        # Simulate random failures
        if random.random() < self.failure_rate:
            await asyncio.sleep(0.1)  # Simulate slow failure
            raise Exception(f"Weather service unavailable (call #{self.call_count})")
        
        # Simulate processing time
        await asyncio.sleep(0.05)
        return f"Weather for {location}: Sunny, 75°F (call #{self.call_count})"

class ResilientTravelAgent:
    """Travel-domain service demonstrating resilience patterns."""
    
    def __init__(self):
        self.name = "resilient_travel_agent"
        
        # Setup resilient remote agents
        self.weather_agent = ResilientRemoteAgent(
            agent_url="http://weather-primary:8080",
            fallback_agent_url="http://weather-backup:8080"
        )
        
        # Simulate unreliable service for testing
        self.unreliable_weather = UnreliableWeatherService(failure_rate=0.4)
    
    async def plan_trip_resilient(self, destination: str) -> Dict[str, Any]:
        """Plan trip with resilient agent communication"""
        print(f"\nPlanning trip to {destination}...")
        
        try:
            # Try to get weather with resilience patterns
            weather_info = await self.weather_agent.call_with_resilience(
                "get_weather",
                location=destination
            )
            
            return {
                "destination": destination,
                "weather": weather_info,
                "status": "success",
                "agent_health": self.weather_agent.get_health_status()
            }
            
        except Exception as e:
            return {
                "destination": destination,
                "error": str(e),
                "status": "failed",
                "agent_health": self.weather_agent.get_health_status()
            }
    
    async def test_unreliable_service(self, location: str, attempts: int = 10):
        """Test circuit breaker with unreliable service"""
        print(f"\nTesting circuit breaker with {attempts} attempts...")
        
        results = []
        
        for i in range(attempts):
            try:
                result = await self.weather_agent.circuit_breaker.call(
                    self.unreliable_weather.get_weather,
                    location
                )
                results.append({"attempt": i + 1, "status": "success", "result": result})
                print(f"Attempt {i + 1}: SUCCESS - {result}")
                
            except Exception as e:
                results.append({"attempt": i + 1, "status": "failed", "error": str(e)})
                print(f"Attempt {i + 1}: FAILED - {e}")
            
            # Show circuit breaker state
            cb_state = self.weather_agent.circuit_breaker.get_state()
            print(f"  Circuit Breaker State: {cb_state['state']} (failures: {cb_state['failure_count']})")
            
            await asyncio.sleep(0.5)
        
        return results

async def main():
    """Demonstrate resilience patterns in A2A communication"""
    print("Circuit Breaker and Resilience Patterns Example")
    print("=" * 48)
    
    # Create resilient travel agent
    travel_agent = ResilientTravelAgent()
    
    print("1. Testing Resilient Trip Planning...")
    
    # Test resilient trip planning
    destinations = ["Paris", "Tokyo", "London"]
    
    for destination in destinations:
        result = await travel_agent.plan_trip_resilient(destination)
        print(f"Trip Plan Result: {result}")
        await asyncio.sleep(1)
    
    print("\n2. Testing Circuit Breaker Pattern...")
    
    # Test circuit breaker with unreliable service
    test_results = await travel_agent.test_unreliable_service("New York", 15)
    
    # Analyze results
    successful = sum(1 for r in test_results if r["status"] == "success")
    failed = len(test_results) - successful
    
    print(f"\nTest Results Summary:")
    print(f"  Total Attempts: {len(test_results)}")
    print(f"  Successful: {successful}")
    print(f"  Failed: {failed}")
    print(f"  Success Rate: {(successful / len(test_results)) * 100:.1f}%")
    
    # Final circuit breaker state
    final_state = travel_agent.weather_agent.circuit_breaker.get_state()
    print(f"\nFinal Circuit Breaker State: {final_state}")

if __name__ == "__main__":
    asyncio.run(main())

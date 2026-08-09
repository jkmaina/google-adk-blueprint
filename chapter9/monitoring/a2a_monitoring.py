#!/usr/bin/env python3
"""
A2A Monitoring and Observability - Chapter 9
Demonstrates comprehensive monitoring for A2A agent systems
"""

import time
import asyncio
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from prometheus_client import Counter, Histogram, Gauge, start_http_server
import logging

# Prometheus metrics
REQUEST_COUNT = Counter('a2a_requests_total', 'Total A2A requests', ['agent', 'method', 'status'])
REQUEST_DURATION = Histogram('a2a_request_duration_seconds', 'A2A request duration', ['agent', 'method'])
ACTIVE_CONNECTIONS = Gauge('a2a_active_connections', 'Active A2A connections', ['agent'])
ERROR_COUNT = Counter('a2a_errors_total', 'Total A2A errors', ['agent', 'error_type'])

@dataclass
class MetricData:
    """Container for agent metrics"""
    request_count: int = 0
    error_count: int = 0
    total_duration: float = 0.0
    avg_response_time: float = 0.0
    last_request: Optional[datetime] = None
    active_connections: int = 0

@dataclass
class HealthStatus:
    """Agent health status information"""
    status: str = "healthy"
    uptime: float = 0.0
    last_check: datetime = field(default_factory=datetime.utcnow)
    errors: list = field(default_factory=list)
    metrics: MetricData = field(default_factory=MetricData)

class A2AMonitor:
    """Comprehensive monitoring for A2A agents"""
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.start_time = time.time()
        self.health_status = HealthStatus()
        self.metrics = MetricData()
        
        # Setup logging
        self.logger = logging.getLogger(f"a2a.{agent_name}")
        self.logger.setLevel(logging.INFO)
        
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def record_request(self, method: str, duration: float, status: str = "success"):
        """Record a request with timing and status"""
        # Update Prometheus metrics
        REQUEST_COUNT.labels(agent=self.agent_name, method=method, status=status).inc()
        REQUEST_DURATION.labels(agent=self.agent_name, method=method).observe(duration)
        
        # Update internal metrics
        self.metrics.request_count += 1
        self.metrics.total_duration += duration
        self.metrics.avg_response_time = self.metrics.total_duration / self.metrics.request_count
        self.metrics.last_request = datetime.utcnow()
        
        # Log request
        self.logger.info(f"Request {method} completed in {duration:.3f}s with status {status}")
    
    def record_error(self, error_type: str, error_message: str):
        """Record an error occurrence"""
        ERROR_COUNT.labels(agent=self.agent_name, error_type=error_type).inc()
        
        self.metrics.error_count += 1
        self.health_status.errors.append({
            "type": error_type,
            "message": error_message,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Keep only last 10 errors
        if len(self.health_status.errors) > 10:
            self.health_status.errors = self.health_status.errors[-10:]
        
        self.logger.error(f"Error {error_type}: {error_message}")
    
    def update_connections(self, count: int):
        """Update active connection count"""
        ACTIVE_CONNECTIONS.labels(agent=self.agent_name).set(count)
        self.metrics.active_connections = count
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get comprehensive health status"""
        uptime = time.time() - self.start_time
        
        # Determine health status
        status = "healthy"
        if self.metrics.error_count > 50:
            status = "unhealthy"
        elif self.metrics.error_count > 10:
            status = "degraded"
        
        return {
            "agent": self.agent_name,
            "status": status,
            "uptime_seconds": uptime,
            "metrics": {
                "requests_total": self.metrics.request_count,
                "errors_total": self.metrics.error_count,
                "avg_response_time": self.metrics.avg_response_time,
                "active_connections": self.metrics.active_connections,
                "last_request": self.metrics.last_request.isoformat() if self.metrics.last_request else None
            },
            "recent_errors": self.health_status.errors[-5:],
            "timestamp": datetime.utcnow().isoformat()
        }

def monitor_a2a_calls(monitor: A2AMonitor):
    """Decorator for monitoring A2A method calls"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            method_name = func.__name__
            
            try:
                result = await func(*args, **kwargs)
                duration = time.time() - start_time
                monitor.record_request(method_name, duration, "success")
                return result
                
            except Exception as e:
                duration = time.time() - start_time
                monitor.record_request(method_name, duration, "error")
                monitor.record_error(type(e).__name__, str(e))
                raise
        
        return wrapper
    return decorator

class MonitoredWeatherAgent:
    """Deterministic weather service with A2A-oriented monitoring hooks.

    This class is deliberately a service object rather than an ADK ``Agent``.
    The runnable A2A server example in ``basic_a2a_agent.py`` shows how tools
    are attached to a real ADK agent and exposed over A2A.
    """
    
    def __init__(self):
        self.agent_name = "monitored_weather_agent"
        self.monitor = A2AMonitor("weather_agent")
    
    async def get_weather(self, location: str) -> str:
        """Get weather with monitoring"""
        started = time.time()
        try:
            await asyncio.sleep(0.1)
            if location.lower() == "error":
                raise ValueError("Invalid location")
            result = f"Weather for {location}: Sunny, 72°F"
            self.monitor.record_request("get_weather", time.time() - started)
            return result
        except Exception as error:
            self.monitor.record_request(
                "get_weather", time.time() - started, "error"
            )
            self.monitor.record_error(type(error).__name__, str(error))
            raise
    
    async def get_forecast(self, location: str, days: int = 3) -> str:
        """Get forecast with monitoring"""
        started = time.time()
        try:
            await asyncio.sleep(0.2)
            if days > 14:
                raise ValueError("Forecast limited to 14 days")
            result = f"{days}-day forecast for {location}"
            self.monitor.record_request("get_forecast", time.time() - started)
            return result
        except Exception as error:
            self.monitor.record_request(
                "get_forecast", time.time() - started, "error"
            )
            self.monitor.record_error(type(error).__name__, str(error))
            raise
    
    async def health_check(self) -> Dict[str, Any]:
        """Health check endpoint"""
        return self.monitor.get_health_status()
    
    async def metrics(self) -> Dict[str, Any]:
        """Metrics endpoint for monitoring systems"""
        return {
            "agent": self.agent_name,
            "metrics": {
                "requests_per_minute": self.monitor.metrics.request_count,
                "error_rate": (self.monitor.metrics.error_count / max(self.monitor.metrics.request_count, 1)) * 100,
                "avg_response_time_ms": self.monitor.metrics.avg_response_time * 1000,
                "uptime_seconds": time.time() - self.monitor.start_time
            },
            "timestamp": datetime.utcnow().isoformat()
        }

class A2AHealthChecker:
    """Health checker for remote A2A agents"""
    
    def __init__(self):
        self.agents = {}
    
    def register_agent(self, name: str, url: str):
        """Register an agent for health monitoring"""
        self.agents[name] = {
            "url": url,
            "last_check": None,
            "status": "unknown",
            "response_time": None
        }
    
    async def check_agent_health(self, name: str) -> Dict[str, Any]:
        """Check health of a specific agent"""
        if name not in self.agents:
            return {"error": "Agent not registered"}
        
        agent_info = self.agents[name]
        start_time = time.time()
        
        try:
            # Simulate health check request
            await asyncio.sleep(0.05)  # Simulate network delay
            
            response_time = time.time() - start_time
            
            agent_info.update({
                "last_check": datetime.utcnow(),
                "status": "healthy",
                "response_time": response_time
            })
            
            return {
                "agent": name,
                "status": "healthy",
                "response_time_ms": response_time * 1000,
                "last_check": agent_info["last_check"].isoformat()
            }
            
        except Exception as e:
            agent_info.update({
                "last_check": datetime.utcnow(),
                "status": "unhealthy",
                "error": str(e)
            })
            
            return {
                "agent": name,
                "status": "unhealthy",
                "error": str(e),
                "last_check": agent_info["last_check"].isoformat()
            }
    
    async def check_all_agents(self) -> Dict[str, Any]:
        """Check health of all registered agents"""
        results = {}
        
        for agent_name in self.agents:
            results[agent_name] = await self.check_agent_health(agent_name)
        
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "agents": results,
            "summary": {
                "total": len(self.agents),
                "healthy": sum(1 for r in results.values() if r.get("status") == "healthy"),
                "unhealthy": sum(1 for r in results.values() if r.get("status") == "unhealthy")
            }
        }

async def main():
    """Demonstrate A2A monitoring and observability"""
    print("A2A Monitoring and Observability Example")
    print("=" * 42)
    
    # Start Prometheus metrics server
    start_http_server(8000)
    print("Prometheus metrics available at http://localhost:8000")
    
    # Create monitored weather agent
    weather_agent = MonitoredWeatherAgent()
    
    print("\n1. Testing Monitored Agent Calls...")
    
    # Make various requests to generate metrics
    locations = ["New York", "London", "Tokyo", "error", "Paris"]
    
    for location in locations:
        try:
            result = await weather_agent.get_weather(location)
            print(f"Weather: {result}")
        except Exception as e:
            print(f"Error getting weather for {location}: {e}")
        
        await asyncio.sleep(0.1)
    
    # Test forecast calls
    for days in [3, 7, 20]:  # 20 will cause an error
        try:
            result = await weather_agent.get_forecast("Boston", days)
            print(f"Forecast: {result}")
        except Exception as e:
            print(f"Error getting forecast: {e}")
    
    # Check health status
    print("\n2. Health Status Check...")
    health = await weather_agent.health_check()
    print(f"Health Status: {health}")
    
    # Get metrics
    print("\n3. Agent Metrics...")
    metrics = await weather_agent.metrics()
    print(f"Metrics: {metrics}")
    
    # Demonstrate health checker for remote agents
    print("\n4. Remote Agent Health Checking...")
    
    health_checker = A2AHealthChecker()
    
    # Register some agents
    health_checker.register_agent("weather-service", "http://weather:8080")
    health_checker.register_agent("transport-service", "http://transport:8081")
    
    # Check all agents
    all_health = await health_checker.check_all_agents()
    print(f"All Agents Health: {all_health}")

if __name__ == "__main__":
    asyncio.run(main())

#!/usr/bin/env python3
"""
JWT Authentication for A2A Protocol - Chapter 9
Demonstrates secure agent-to-agent communication using JWT tokens
"""

import jwt
import hmac
import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from functools import wraps
import asyncio

class JWTAuthManager:
    """Manages JWT token creation and validation for A2A authentication"""
    
    def __init__(self, secret_key: str, algorithm: str = "HS256"):
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.token_expiry = timedelta(hours=1)
    
    def create_token(self, agent_id: str, permissions: list = None) -> str:
        """Create JWT token for agent authentication"""
        payload = {
            "agent_id": agent_id,
            "permissions": permissions or [],
            "iat": datetime.utcnow(),
            "exp": datetime.utcnow() + self.token_expiry,
            "iss": "a2a-auth-service"
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def validate_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Validate JWT token and return payload if valid"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            
            # Check if token is expired
            if datetime.utcnow() > datetime.fromtimestamp(payload["exp"]):
                return None
                
            return payload
            
        except jwt.InvalidTokenError:
            return None
    
    def refresh_token(self, token: str) -> Optional[str]:
        """Refresh JWT token if valid and not expired"""
        payload = self.validate_token(token)
        if not payload:
            return None
        
        # Create new token with same permissions
        return self.create_token(
            agent_id=payload["agent_id"],
            permissions=payload.get("permissions", [])
        )

def require_auth(auth_manager: JWTAuthManager, required_permissions: list = None):
    """Decorator for requiring JWT authentication on agent methods"""
    def decorator(func):
        @wraps(func)
        async def wrapper(self, *args, **kwargs):
            # Extract token from request headers (simulated)
            token = getattr(self, '_current_token', None)
            
            if not token:
                raise PermissionError("Authentication token required")
            
            # Validate token
            manager = auth_manager or self.auth_manager
            payload = manager.validate_token(token)
            if not payload:
                raise PermissionError("Invalid or expired token")
            
            # Check permissions if required
            if required_permissions:
                user_permissions = payload.get("permissions", [])
                if not all(perm in user_permissions for perm in required_permissions):
                    raise PermissionError("Insufficient permissions")
            
            # Store agent context
            self._current_agent_id = payload["agent_id"]
            self._current_permissions = payload.get("permissions", [])
            
            return await func(self, *args, **kwargs)
        
        return wrapper
    return decorator

class SecureWeatherAgent:
    """Weather service protected by JWT authentication.

    Authentication belongs at the service boundary. A real ADK agent can use
    this service through an authenticated tool or per-invocation A2A headers.
    """
    
    def __init__(self, auth_manager: JWTAuthManager):
        self.name = "secure_weather_agent"
        self.auth_manager = auth_manager
        self._current_token = None
        self._current_agent_id = None
        self._current_permissions = None
    
    def set_auth_token(self, token: str):
        """Set authentication token for requests"""
        self._current_token = token
    
    @require_auth(auth_manager=None, required_permissions=["weather:read"])
    async def get_weather(self, location: str) -> str:
        """Get weather with authentication required"""
        return f"Weather for {location}: Sunny, 75°F (accessed by {self._current_agent_id})"
    
    @require_auth(auth_manager=None, required_permissions=["weather:read", "weather:forecast"])
    async def get_forecast(self, location: str, days: int = 3) -> str:
        """Get forecast with enhanced permissions required"""
        return f"{days}-day forecast for {location} (accessed by {self._current_agent_id})"
    
    async def authenticate_agent(self, agent_id: str, api_key: str) -> str:
        """Authenticate agent and return JWT token"""
        # Simulate API key validation
        valid_agents = {
            "travel_planner": os.environ.get("A2A_TRAVEL_PLANNER_API_KEY"),
            "notification_service": os.environ.get("A2A_NOTIFICATION_API_KEY"),
        }
        
        expected_key = valid_agents.get(agent_id)
        if not expected_key or not hmac.compare_digest(expected_key, api_key):
            raise ValueError("Invalid agent credentials")
        
        # Determine permissions based on agent type
        permissions = {
            "travel_planner": ["weather:read", "weather:forecast"],
            "notification_service": ["weather:read"]
        }
        
        return self.auth_manager.create_token(
            agent_id=agent_id,
            permissions=permissions.get(agent_id, [])
        )

class SecureA2AClient:
    """A2A client with JWT authentication support"""
    
    def __init__(self, auth_manager: JWTAuthManager):
        self.auth_manager = auth_manager
        self.token = None
        self.agent_id = None
    
    async def authenticate(self, token: str, server_url: str) -> bool:
        """Accept a server-issued token after validating it locally."""
        try:
            payload = self.auth_manager.validate_token(token)
            if not payload:
                return False
            self.token = token
            self.agent_id = payload["agent_id"]
            return True
            
        except Exception as e:
            print(f"Authentication failed: {e}")
            return False
    
    async def call_agent(self, method: str, **kwargs) -> Any:
        """Make authenticated call to remote agent"""
        if not self.token:
            raise ValueError("Not authenticated")
        
        # Validate token before making request
        payload = self.auth_manager.validate_token(self.token)
        if not payload:
            raise ValueError("Token expired, re-authentication required")
        
        # Simulate remote agent call with token
        print(f"Calling {method} with token for agent {self.agent_id}")
        return f"Response from {method} with args {kwargs}"

async def main():
    """Demonstrate JWT authentication in A2A protocol"""
    print("JWT Authentication Example for A2A Protocol")
    print("=" * 45)
    
    # Initialize auth manager
    jwt_secret = os.environ.get("A2A_JWT_SECRET")
    planner_api_key = os.environ.get("A2A_TRAVEL_PLANNER_API_KEY")
    if not jwt_secret or not planner_api_key:
        raise RuntimeError(
            "Set A2A_JWT_SECRET and A2A_TRAVEL_PLANNER_API_KEY in your local "
            "environment. Never commit or print either value."
        )
    auth_manager = JWTAuthManager(jwt_secret)
    
    # Create secure weather agent
    weather_agent = SecureWeatherAgent(auth_manager)
    
    print("\n1. Agent Authentication...")
    
    # Authenticate travel planner agent
    try:
        token = await weather_agent.authenticate_agent(
            agent_id="travel_planner",
            api_key=planner_api_key
        )
        print("Authentication successful; token retained in memory.")
        
        # Set token for weather agent
        weather_agent.set_auth_token(token)
        
        # Test authenticated calls
        print("\n2. Making Authenticated Calls...")
        
        weather_result = await weather_agent.get_weather("New York")
        print(f"Weather Result: {weather_result}")
        
        forecast_result = await weather_agent.get_forecast("New York", 5)
        print(f"Forecast Result: {forecast_result}")
        
    except Exception as e:
        print(f"Authentication error: {e}")
        return
    
    # Demonstrate client-side authentication
    print("\n3. Client-Side Authentication...")
    
    client = SecureA2AClient(auth_manager)
    
    auth_success = await client.authenticate(
        token=token,
        server_url="http://weather-agent:8080",
    )
    
    if auth_success:
        print("Client authentication successful")
        
        # Make authenticated calls
        response = await client.call_agent("get_weather", location="Paris")
        print(f"Client Response: {response}")
    
    # Demonstrate token validation
    print("\n4. Token Validation...")
    
    payload = auth_manager.validate_token(token)
    print(f"Token Payload: {payload}")
    
    # Test token refresh
    new_token = auth_manager.refresh_token(token)
    print("Token refresh succeeded:", new_token is not None)

if __name__ == "__main__":
    asyncio.run(main())

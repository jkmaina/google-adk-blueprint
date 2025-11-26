# tests/test_order_agent.py
"""Test suite for order support agent."""

import asyncio

from agents.order_agent import create_order_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types


class TestOrderAgent:
    """Test cases for order support agent functionality."""
    
    async def setup_test_agent(self):
        """Set up agent for testing."""
        order_agent = create_order_agent()
        session_service = InMemorySessionService()
        session = await session_service.create_session(
            app_name="test_order_app",
            user_id="test_user",
            session_id="test_session"
        )
        
        runner = Runner(
            agent=order_agent,
            app_name="test_order_app",
            session_service=session_service
        )
        
        return runner
    
    async def send_message(self, runner, message: str) -> str:
        """Send message to agent and return response."""
        content = types.Content(
            role='user',
            parts=[types.Part(text=message)]
        )
        
        events = runner.run_async(
            user_id="test_user",
            session_id="test_session",
            new_message=content
        )
        
        async for event in events:
            if event.is_final_response():
                return event.content.parts[0].text
        
        return ""
    
    async def test_valid_order_lookup(self):
        """Test looking up a valid order."""
        runner = await self.setup_test_agent()
        response = await self.send_message(runner, "What's the status of order ORD-12345678?")
        
        assert "shipped" in response.lower()
        assert "1Z999AA1234567890" in response
        assert "laptop" in response.lower()
    
    async def test_invalid_order_format(self):
        """Test invalid order ID format."""
        runner = await self.setup_test_agent()
        response = await self.send_message(runner, "Check order ABC-123")
        
        assert "invalid" in response.lower() or "format" in response.lower()
        assert "ORD-" in response
    
    async def test_order_not_found(self):
        """Test order not found scenario."""
        runner = await self.setup_test_agent()
        response = await self.send_message(runner, "Status of ORD-99999999?")
        
        assert "not found" in response.lower()

async def run_all_tests():
    """Run all test scenarios."""
    test_cases = [
        ("Valid Order Lookup", "What's the status of order ORD-12345678?"),
        ("Processing Order", "Can you check order ORD-87654321 for me?"),
        ("Order Not Found", "I need to know about order ORD-99999999"),
        ("Invalid Format", "What's the status of my order ABC-123?"),
        ("No Order ID", "Can you help me track my shipment?")
    ]
    
    print("Running Order Agent Test Suite")
    print("=" * 50)
    
    runner = await TestOrderAgent().setup_test_agent()
    
    for test_name, query in test_cases:
        print(f"\n🧪 TEST: {test_name}")
        print(f"Query: {query}")
        print("-" * 30)
        
        response = await TestOrderAgent().send_message(runner, query)
        print(f"Response: {response}")

if __name__ == "__main__":
    asyncio.run(run_all_tests())
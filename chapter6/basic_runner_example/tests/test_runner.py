# tests/test_runner.py
"""Test Runner functionality."""

import asyncio

import pytest
from dotenv import load_dotenv
from agents.simple_agent import create_simple_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

load_dotenv()


class TestBasicRunner:
    """Test basic Runner functionality."""
    
    async def setup_test_runner(self):
        """Set up Runner for testing."""
        agent = create_simple_agent()
        session_service = InMemorySessionService()        
        
        session = await session_service.create_session(
            app_name="test_app",
            user_id="test_user",
            session_id="test_session"
        )
        
        runner = Runner(
            agent=agent,
            app_name="test_app",
            session_service=session_service            
        )
        
        return runner
    
    @pytest.mark.asyncio
    async def test_basic_interaction(self):
        """Test basic agent interaction."""
        runner = await self.setup_test_runner()
        
        # Test message
        message = types.Content(
            role='user',
            parts=[types.Part(text="Hello, how are you?")]
        )
        
        # Execute
        events = runner.run_async(
            user_id="test_user",
            session_id="test_session",
            new_message=message
        )
        
        # Collect events
        event_list = []
        async for event in events:
            event_list.append(event)
            if event.is_final_response():
                break
        
        # Verify
        assert len(event_list) > 0
        assert any(event.author == "simple_assistant" for event in event_list)
        print("✅ Basic interaction test passed!")
    
    @pytest.mark.asyncio
    async def test_tool_usage(self):
        """Test tool usage through Runner."""
        runner = await self.setup_test_runner()
        
        # Test time query
        message = types.Content(
            role='user',
            parts=[types.Part(text="What time is it?")]
        )
        
        # Execute
        events = runner.run_async(
            user_id="test_user",
            session_id="test_session",
            new_message=message
        )
        
        # Look for tool usage
        tool_used = False
        async for event in events:
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.function_call and part.function_call.name == "get_current_time":
                        tool_used = True
            
            if event.is_final_response():
                break
        
        assert tool_used, "Tool should have been used for time query"
        print("✅ Tool usage test passed!")

async def run_tests():
    """Run all tests."""
    print("🧪 Running Runner Tests...")
    
    test_runner = TestBasicRunner()
    
    try:
        await test_runner.test_basic_interaction()
        await test_runner.test_tool_usage()
        print("🎉 All tests passed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    asyncio.run(run_tests())
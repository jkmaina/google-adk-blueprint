# tests/test_search_agent.py
"""Test suite for Google Search agent."""

import asyncio
from agents.search_agent import create_search_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

async def test_search_functionality():
    """Test Google Search tool functionality."""
    # Setup
    agent = create_search_agent()
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name="test_search_app",
        user_id="test_user",
        session_id="test_session"
    )
    
    runner = Runner(
        agent=agent,
        app_name="test_search_app",
        session_service=session_service
    )
    
    # Test query
    test_query = "What is the capital of France?"
    content = types.Content(
        role='user',
        parts=[types.Part(text=test_query)]
    )
    
    print(f"Testing search query: {test_query}")
    
    events = runner.run_async(
        user_id="test_user",
        session_id="test_session",
        new_message=content
    )
    
    async for event in events:
        if event.is_final_response():
            response = event.content.parts[0].text
            print(f"Search result: {response}")
            
            # Verify response contains expected information
            assert "Paris" in response
            print("✅ Search test passed!")
            break

if __name__ == "__main__":
    asyncio.run(test_search_functionality())
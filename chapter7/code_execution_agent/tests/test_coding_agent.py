# tests/test_coding_agent.py
"""Test suite for code execution agent."""

import asyncio

import pytest

from agents.coding_agent import create_coding_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types


@pytest.mark.asyncio
async def test_code_execution():
    """Test code execution functionality."""
    # Setup
    agent = create_coding_agent()
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name="test_coding_app",
        user_id="test_user",
        session_id="test_session"
    )
    
    runner = Runner(
        agent=agent,
        app_name="test_coding_app",
        session_service=session_service
    )
    
    # Test cases
    test_cases = [
        ("Simple Math", "Calculate 15 * 23 + 7"),
        ("List Operations", "Create a list of squares from 1 to 5"),
        ("Function Definition", "Write a function to check if a number is even")
    ]
    
    try:
        for test_name, task in test_cases:
            print(f"\n🧪 Testing: {test_name}")
            print(f"Task: {task}")

            content = types.Content(
                role='user',
                parts=[types.Part(text=task)]
            )

            responses = []
            async for event in runner.run_async(
                user_id=session.user_id,
                session_id=session.id,
                new_message=content
            ):
                if event.output is not None:
                    responses.append(str(event.output))
                elif event.content and event.content.parts:
                    responses.extend(
                        part.text for part in event.content.parts if part.text
                    )

            assert responses, f"{test_name} produced no code-execution output"
            response = "\n".join(responses)
            print(f"Response: {response[:200]}...")
            print("✅ Code execution test passed!")
    finally:
        await runner.close()

if __name__ == "__main__":
    asyncio.run(test_code_execution())

# main.py
"""Main application entry point for order support agent."""

import asyncio

from agents.order_agent import create_order_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types


async def setup_agent_session():
    """Set up the agent session for testing."""
    # Create agent
    order_agent = create_order_agent()

    # Set up session service
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name="order_support_app", user_id="customer_123", session_id="session_456"
    )

    # Create runner
    runner = Runner(
        agent=order_agent, app_name="order_support_app", session_service=session_service
    )

    return runner, session


async def chat_with_agent(runner, query: str):
    """Send a message to the agent and get response."""
    print(f"\nUser: {query}")

    # Create message content
    content = types.Content(role="user", parts=[types.Part(text=query)])

    # Get agent response
    events = runner.run_async(
        user_id="customer_123", session_id="session_456", new_message=content
    )

    async for event in events:
        if event.is_final_response():
            print(f"Agent: {event.content.parts[0].text}")
            break


async def main():
    """Main application function."""
    print("Setting up Order Support Agent...")

    # Load environment variables from .env file
    from dotenv import load_dotenv

    load_dotenv()

    runner, session = await setup_agent_session()

    # Interactive chat loop
    print("\nOrder Support Agent Ready! Type 'quit' to exit.")

    while True:
        try:
            user_input = input("\nYou: ").strip()
            if user_input.lower() in ["quit", "exit", "bye"]:
                print("Goodbye!")
                break

            if user_input:
                await chat_with_agent(runner, user_input)

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    asyncio.run(main())

# main.py
"""Code execution agent application."""

import asyncio

from agents.coding_agent import create_coding_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types


async def setup_coding_session():
    """Set up coding agent session."""
    coding_agent = create_coding_agent()
    session_service = InMemorySessionService()

    session = await session_service.create_session(
        app_name="coding_assistant_app",
        user_id="developer_001",
        session_id="coding_session_001",
    )

    runner = Runner(
        agent=coding_agent,
        app_name="coding_assistant_app",
        session_service=session_service,
    )

    return runner, session


async def execute_coding_task(runner, session, task: str):
    """Send coding task to agent."""
    print(f"\n💻 Task: {task}")
    print("-" * 50)

    content = types.Content(role="user", parts=[types.Part(text=task)])

    events = runner.run_async(
        user_id="developer_001", session_id="coding_session_001", new_message=content
    )

    async for event in events:
        if event.is_final_response():
            response = event.content.parts[0].text
            print(f"🤖 Agent Response:\n{response}")
            break


async def main():
    """Main coding assistant application."""
    print("🚀 Starting Python Coding Agent...")

    # Load environment variables from .env file
    from dotenv import load_dotenv

    load_dotenv()

    runner, session = await setup_coding_session()

    # Example coding tasks
    coding_tasks = [
        "Calculate the factorial of 10 and show the code",
        "Create a function to find prime numbers up to 50",
        "Generate a simple data visualization of [1,4,9,16,25] using matplotlib",
        "Sort this list using bubble sort: [64, 34, 25, 12, 22, 11, 90]",
    ]

    for task in coding_tasks:
        await execute_coding_task(runner, session, task)
        print("\n" + "=" * 60)


if __name__ == "__main__":
    asyncio.run(main())

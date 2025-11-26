# main.py
"""Google Search agent application."""

import asyncio

from agents.search_agent import create_search_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types


async def setup_search_session():
    """Set up search agent session."""
    search_agent = create_search_agent()
    session_service = InMemorySessionService()

    session = await session_service.create_session(
        app_name="web_search_app",
        user_id="researcher_001",
        session_id="search_session_001",
    )

    runner = Runner(
        agent=search_agent, app_name="web_search_app", session_service=session_service
    )

    return runner, session


async def search_query(runner, query: str):
    """Send search query to agent."""
    print(f"\n🔍 Searching: {query}")

    content = types.Content(role="user", parts=[types.Part(text=query)])

    events = runner.run_async(
        user_id="researcher_001", session_id="search_session_001", new_message=content
    )

    async for event in events:
        if event.is_final_response():
            response = event.content.parts[0].text
            print(f"\n📋 Results:\n{response}")

            # Handle rendered content (required for production)
            if hasattr(event.content, "rendered_content"):
                print(f"\n🎨 Rendered Content: {event.content.rendered_content}")
            break


async def main():
    """Main search application."""
    print("🚀 Starting Google Search Agent...")

    # Load environment variables from .env file
    from dotenv import load_dotenv

    load_dotenv()

    runner, session = await setup_search_session()

    # Example searches
    search_queries = [
        "What are the latest developments in AI agents in 2025?",
        "Current stock price of Google (Alphabet)",
        "Recent news about climate change initiatives",
    ]

    for query in search_queries:
        await search_query(runner, query)
        await asyncio.sleep(2)  # Rate limiting


if __name__ == "__main__":
    asyncio.run(main())

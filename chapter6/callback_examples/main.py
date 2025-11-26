# main.py
"""Demonstration of logging callbacks."""

import asyncio

from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents.monitored_agent import create_monitored_agent

load_dotenv()


async def setup_monitored_session():
    """Set up monitored agent session."""
    print("🔧 Setting up Monitored Agent...")
    
    agent = create_monitored_agent()
    session_service = InMemorySessionService()
    
    session = await session_service.create_session(
        app_name="monitoring_demo",
        user_id="demo_user",
        session_id="demo_session"
    )
    
    runner = Runner(
        agent=agent,
        app_name="monitoring_demo",
        session_service=session_service
    )
    
    print("✅ Monitored agent ready!")
    return runner, session

async def run_monitored_conversation(runner, session, queries: list):
    """Run conversation with comprehensive logging."""
    print(f"\n🚀 Running {len(queries)} monitored interactions...")
    
    for i, query in enumerate(queries, 1):
        print(f"\n{'='*60}")
        print(f"INTERACTION {i}/{len(queries)}")
        print('='*60)
        print(f"👤 User: {query}")
        
        content = types.Content(
            role='user',
            parts=[types.Part(text=query)]
        )
        
        events = runner.run_async(
            user_id=session.user_id,
            session_id=session.id,
            new_message=content
        )
        
        async for event in events:
            # Debug: print event info
            print(f"  Event from: {event.author}, final: {event.is_final_response()}, has_content: {bool(event.content)}")
            
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        print(f"🤖 Agent: {part.text}")
                    elif part.function_call:
                        print(f"🔧 Tool Call: {part.function_call.name}")
                    elif part.function_response:
                        print(f"✅ Tool Result: {part.function_response.response}")
            
            if event.is_final_response():
                break        

async def main():
    """Main monitoring demonstration."""
    print("🌟 Callback Logging Demo")
    print("=" * 40)
    
    # Setup
    runner, session = await setup_monitored_session()
    
    # Test queries that will trigger different callback scenarios
    test_queries = [
        "Hello! How are you?",
        "What's the weather in Tokyo?",
        "How about London?",
        "What's the weather like in Paris?",
        "Thank you for your help!"
    ]
    
    await run_monitored_conversation(runner, session, test_queries)
    
    print("\n🎉 Monitoring demo completed!")
    print("Check the console output above to see all callback logs.")

if __name__ == "__main__":
    asyncio.run(main())
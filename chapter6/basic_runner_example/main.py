import asyncio
import os

from agents.simple_agent import create_simple_agent
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

# Load environment variables
load_dotenv()


async def setup_runner():
    """Set up Runner with services."""
    print("🔧 Setting up Runner...")

    # Create agent
    agent = create_simple_agent()
    print(f"✅ Agent created: {agent.name}")

    # Create services
    session_service = InMemorySessionService()
    print("✅ Services initialized")

    # Create session
    session = await session_service.create_session(
        app_name=os.getenv("APP_NAME", "basic_runner_example"),
        user_id="demo_user",
        session_id="demo_session",
    )
    print(f"✅ Session created: {session.id}")

    # Create runner
    runner = Runner(
        agent=agent,
        app_name=os.getenv("APP_NAME", "basic_runner_example"),
        session_service=session_service        
    )
    print("✅ Runner initialized")

    return runner, session


async def chat_with_agent(runner, session, message: str):
    """Send message to agent and display response."""
    print(f"\n👤 User: {message}")

    # Create message content
    user_message = types.Content(role="user", parts=[types.Part(text=message)])

    # Execute agent
    events = runner.run_async(
        user_id=session.user_id, session_id=session.id, new_message=user_message
    )

    # Process events
    print("🔄 Processing events...")
    async for event in events:
        # Display event information
        print(f"📨 Event from {event.author}")

        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    print(f"💬 Text: {part.text}")
                elif part.function_call:
                    print(
                        f"🔧 Tool Call: {part.function_call.name}({part.function_call.args})"
                    )
                elif part.function_response:
                    print(f"📋 Tool Result: {part.function_response.response}")

        # Check for final response
        if event.is_final_response():
            print("✅ Conversation turn complete!")
            break


async def interactive_demo():
    """Run interactive demonstration."""
    print("🚀 Basic Runner Usage Demo")
    print("=" * 40)

    # Setup
    runner, session = await setup_runner()

    # Predefined demo messages
    demo_messages = [
        "Hello! How are you?",
        "What time is it?",
        "What day of the week is today?",
        "Thank you for your help!",
    ]

    print(f"\n🎯 Running {len(demo_messages)} demo interactions...")

    for i, message in enumerate(demo_messages, 1):
        print(f"\n{'='*50}")
        print(f"DEMO INTERACTION {i}/{len(demo_messages)}")
        print("=" * 50)

        await chat_with_agent(runner, session, message)

        # Brief pause between interactions
        await asyncio.sleep(1)

    print("\n🎉 Demo completed successfully!")


async def interactive_chat():
    """Run interactive chat mode."""
    print("🚀 Interactive Chat Mode")
    print("=" * 40)
    print("Type 'quit' to exit")

    # Setup
    runner, session = await setup_runner()

    while True:
        try:
            # Get user input
            user_input = input("\n👤 You: ").strip()

            if user_input.lower() in ["quit", "exit", "bye"]:
                print("👋 Goodbye!")
                break

            if user_input:
                await chat_with_agent(runner, session, user_input)

        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


async def main():
    """Main application entry point."""
    print("🌟 Basic Runner Example")
    print("Choose mode:")
    print("1. Demo mode (predefined interactions)")
    print("2. Interactive chat mode")

    try:
        choice = input("\nEnter choice (1 or 2): ").strip()

        if choice == "1":
            await interactive_demo()
        elif choice == "2":
            await interactive_chat()
        else:
            print("Invalid choice. Running demo mode...")
            await interactive_demo()

    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Application error: {e}")


if __name__ == "__main__":
    asyncio.run(main())

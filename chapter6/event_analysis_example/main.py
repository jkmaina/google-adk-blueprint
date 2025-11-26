# main.py
"""Event analysis demonstration application."""

import asyncio
import json

from analyzers.event_analyzer import EventAnalyzer
from dotenv import load_dotenv
from examples.sample_agent import create_sample_agent
from google.adk.artifacts import InMemoryArtifactService
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from utils.event_logger import EventLogger

# Load environment variables
load_dotenv()

async def setup_event_demo():
    """Set up event analysis demonstration."""
    print("🔧 Setting up Event Analysis Demo...")
    
    # Create components
    agent = create_sample_agent()
    session_service = InMemorySessionService()
    artifact_service = InMemoryArtifactService()
    
    # Create session with initial state
    session = await session_service.create_session(
        app_name="event_analysis_demo",
        user_id="demo_user",
        session_id="event_session"
    )
    
    # Set initial user state
    session.state.update({
        "user:name": "Alice",
        "user:preferences": {"theme": "dark", "language": "en"},
        "app:version": "1.0.0"
    })
    
    # Create runner
    runner = Runner(
        agent=agent,
        app_name="event_analysis_demo",
        session_service=session_service,
        artifact_service=artifact_service
    )
    
    print("✅ Event demo setup complete!")
    return runner

async def run_conversation_with_analysis(runner, messages: list):
    """Run conversation and analyze all events."""
    event_logger = EventLogger()
    event_analyzer = EventAnalyzer()
    all_events = []
    
    print(f"\n🚀 Starting conversation with {len(messages)} messages...")
    
    for i, message_text in enumerate(messages, 1):
        print(f"\n{'='*80}")
        print(f"MESSAGE {i}/{len(messages)}: {message_text}")
        print('='*80)
        
        # Create message
        message = types.Content(
            role='user',
            parts=[types.Part(text=message_text)]
        )
        
        # Execute and collect events
        events = runner.run_async(
            user_id="demo_user",
            session_id="event_session",
            new_message=message
        )
        
        async for event in events:
            # Log event in real-time
            event_logger.log_event(event)
            all_events.append(event)
            
            if event.is_final_response():
                break
        
        # Brief pause between messages
        await asyncio.sleep(0.5)
    
    # Generate comprehensive analysis
    print(f"\n🔍 Generating comprehensive event analysis...")
    analysis_report = event_analyzer.generate_comprehensive_report(all_events)
    
    # Display summary
    event_logger.print_summary()
    
    # Display detailed analysis
    print_detailed_analysis(analysis_report)
    
    return all_events, analysis_report

def print_detailed_analysis(report: dict):
    """Print detailed analysis report."""
    print(f"\n📈 DETAILED ANALYSIS REPORT")
    print("="*60)
    
    # Conversation Flow
    flow = report["conversation_flow"]
    print(f"\n🗣️  CONVERSATION FLOW:")
    print(f"   Total Turns: {flow['total_turns']}")
    print(f"   User Messages: {flow['user_messages']}")
    print(f"   Agent Responses: {flow['agent_responses']}")
    print(f"   Tool Interactions: {flow['tool_interactions']}")
    
    # Tool Usage
    tools = report["tool_usage"]
    print(f"\n🔧 TOOL USAGE:")
    print(f"   Tools Used: {', '.join(tools['tools_used'])}")
    print(f"   Tool Call Sequence: {len(tools['tool_call_sequence'])} calls")
    
    for tool, success_data in tools["tool_success_rate"].items():
        rate = (success_data["success"] / success_data["total"]) * 100
        print(f"   {tool}: {rate:.1f}% success rate ({success_data['success']}/{success_data['total']})")
    
    # State Changes
    state = report["state_changes"]
    print(f"\n🔄 STATE EVOLUTION:")
    print(f"   Total Changes: {state['total_state_changes']}")
    print(f"   Keys Modified: {', '.join(state['state_keys_modified'])}")
    print(f"   Prefix Usage: {state['state_prefixes']}")
    
    print(f"\n⏱️  TIMING:")
    print(f"   Total Duration: {report['duration']:.2f} seconds")
    print(f"   Total Events: {report['event_count']}")

async def interactive_event_demo():
    """Run interactive event analysis demo."""
    print("🌟 Interactive Event Analysis Demo")
    print("="*50)
    
    runner = await setup_event_demo()
    
    # Predefined conversation scenarios
    scenarios = {
        "1": {
            "name": "Mathematical Conversation",
            "messages": [
                "Hello! Can you help me with some math?",
                "What is 15 + 27?",
                "Now calculate 8 * 9",
                "What's my calculation history?"
            ]
        },
        "2": {
            "name": "User Information Flow",
            "messages": [
                "Hi there! What do you know about me?",
                "Can you get my user preferences?",
                "Calculate 100 / 4 for me",
                "Show me all my information"
            ]
        },
        "3": {
            "name": "Mixed Interaction",
            "messages": [
                "Hello! I'm Alice and I need help",
                "Calculate the square root of 144... wait, just do 12 * 12",
                "What's in my calculation history?",
                "Get my user preferences and name"
            ]
        }
    }
    
    print("Choose a scenario:")
    for key, scenario in scenarios.items():
        print(f"{key}. {scenario['name']} ({len(scenario['messages'])} messages)")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice in scenarios:
        scenario = scenarios[choice]
        print(f"\n🎯 Running scenario: {scenario['name']}")
        
        events, analysis = await run_conversation_with_analysis(runner, scenario["messages"])
        
        # Save analysis to file
        with open(f"analysis_report_{choice}.json", "w") as f:
            json.dump(analysis, f, indent=2, default=str)
        print(f"\n💾 Analysis saved to analysis_report_{choice}.json")
        
    else:
        print("Invalid choice. Running default scenario...")
        await run_conversation_with_analysis(runner, scenarios["1"]["messages"])

if __name__ == "__main__":
    asyncio.run(interactive_event_demo())
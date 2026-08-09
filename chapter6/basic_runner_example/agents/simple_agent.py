# agents/simple_agent.py
"""Simple agent for demonstrating Runner usage."""

from google.adk.agents import LlmAgent


def get_current_time() -> dict:
    """Get current time - simple tool for demonstration."""
    from datetime import datetime
    
    current_time = datetime.now()
    
    return {
        "status": "success",
        "current_time": current_time.strftime("%Y-%m-%d %H:%M:%S"),
        "day_of_week": current_time.strftime("%A"),
        "timezone": "Local"
    }

def create_simple_agent() -> LlmAgent:
    """Create a simple agent with basic capabilities."""
    return LlmAgent(
        name="simple_assistant",
        model="gemini-3.5-flash",
        instruction="""You are a helpful assistant with access to current time information.

CAPABILITIES:
- Answer general questions
- Provide current time using get_current_time tool
- Have friendly conversations

GUIDELINES:
- Be helpful and concise
- Use the time tool when users ask about time
- Provide clear, accurate responses""",
        tools=[get_current_time]
    )

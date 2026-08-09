# examples/sample_agent.py
"""Sample agent for event analysis demonstration."""

from typing import Optional

from google.adk.agents import LlmAgent
from google.adk.tools.tool_context import ToolContext


def calculate_math(expression: str, tool_context: ToolContext = None) -> dict:
    """Calculate mathematical expressions safely."""
    try:
        # Simple evaluation (in production, use a safer math parser)
        allowed_chars = set('0123456789+-*/().')
        if not all(c in allowed_chars or c.isspace() for c in expression):
            return {"status": "error", "error": "Invalid characters in expression"}
        
        result = eval(expression)
        
        # Update state with calculation history
        if tool_context:
            history = tool_context.state.get("calculation_history", [])
            history.append({"expression": expression, "result": result})
            tool_context.state["calculation_history"] = history[-10:]  # Keep last 10
            tool_context.state["last_calculation"] = result
        
        return {
            "status": "success",
            "expression": expression,
            "result": result
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "expression": expression
        }

def get_user_info(info_type: str, tool_context: ToolContext = None) -> dict:
    """Get user information from state."""
    if not tool_context:
        return {"status": "error", "error": "No context available"}
    
    user_data = {
        "name": tool_context.state.get("user:name", "Unknown"),
        "preferences": tool_context.state.get("user:preferences", {}),
        "history": tool_context.state.get("calculation_history", [])
    }
    
    if info_type == "all":
        return {"status": "success", "data": user_data}
    elif info_type in user_data:
        return {"status": "success", "data": {info_type: user_data[info_type]}}
    else:
        return {"status": "error", "error": f"Unknown info type: {info_type}"}

def create_sample_agent() -> LlmAgent:
    """Create sample agent for event analysis."""
    return LlmAgent(
        name="event_demo_agent",
        model="gemini-3.5-flash",
        instruction="""You are a helpful assistant with mathematical and user information capabilities.

CAPABILITIES:
- Perform calculations using calculate_math tool
- Access user information using get_user_info tool
- Maintain conversation state and history

GUIDELINES:
- Use tools when appropriate
- Be helpful and informative
- Keep track of user interactions
- Provide clear explanations""",
        tools=[calculate_math, get_user_info]
    )

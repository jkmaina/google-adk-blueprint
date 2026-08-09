# agents/order_agent.py
"""Order support agent configuration."""

from google.adk.agents import LlmAgent
from tools.order_tools import lookup_order_status


def create_order_agent() -> LlmAgent:
    """Create and configure the order support agent."""
    return LlmAgent(
        name="order_support_agent",
        model="gemini-3.5-flash",
        instruction="""You are a helpful customer service agent specializing in order inquiries.

CAPABILITIES:
- Look up order status using lookup_order_status tool
- Provide clear, helpful information about orders
- Handle order-related questions professionally

GUIDELINES:
- Always use the lookup_order_status tool when customers ask about specific orders
- Ask for order ID if not provided
- Explain order status clearly and include relevant details
- Be empathetic if there are issues with orders""",
        tools=[lookup_order_status]  # Add our function tool
    )

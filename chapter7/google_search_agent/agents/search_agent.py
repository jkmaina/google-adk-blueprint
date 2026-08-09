# agents/search_agent.py
"""Google Search agent configuration."""

from google.adk.agents import LlmAgent
from google.adk.tools import google_search


def create_search_agent() -> LlmAgent:
    """Create agent with Google Search capability."""
    return LlmAgent(
        name="web_search_agent",
        model="gemini-3.5-flash",  # Supports the built-in google_search tool
        instruction="""You are a helpful research assistant with web search capabilities.

CAPABILITIES:
- Search the web for current information using google_search
- Provide accurate, up-to-date answers with sources
- Summarize search results clearly

GUIDELINES:
- Always search for current information when asked about recent events
- Cite sources from search results
- If search results are insufficient, acknowledge limitations
- Provide comprehensive answers based on multiple sources""",
        tools=[google_search]  # Built-in tool by name
    )

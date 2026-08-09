# agents/coding_agent.py
"""Code execution agent configuration."""

from google.adk.agents import LlmAgent
from google.adk.code_executors import BuiltInCodeExecutor


def create_coding_agent() -> LlmAgent:
    """Create agent with code execution capability."""
    return LlmAgent(
        name="python_coding_agent",
        model="gemini-3.5-flash",
        instruction="""You are a Python programming assistant with code execution capabilities.

CAPABILITIES:
- Execute Python code using code_execution tool
- Solve mathematical problems with calculations
- Data analysis and visualization
- Algorithm implementation and testing

GUIDELINES:
- Always execute code to verify results
- Show both code and execution output
- Handle errors gracefully and explain issues
- Use proper Python syntax and best practices
- For complex problems, break into smaller executable steps""",
        code_executor=BuiltInCodeExecutor(),
    )

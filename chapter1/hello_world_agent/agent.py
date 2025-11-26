# Import the core Agent class from the ADK library
from google.adk.agents import Agent
# Define the main agent for our application.
# ADK looks for a variable named 'root_agent' by default to run.
root_agent = Agent(
    name="hello_world_agent",
    model="gemini-2.5-flash",
    
    description="A friendly agent that introduces itself.",
    instruction="You are a helpful and friendly AI agent created with Google's Agent Development Kit. Introduce yourself and then answer the user's question."
)

from google.adk.agents import LlmAgent
from google.adk.tools import agent_tool, google_search

# Define worker agents
web_searcher = LlmAgent(
    name="web_search_agent",
    model="gemini-2.0-flash",
    description="Performs web searches for information.",
    instruction="Search the web and return relevant results.",
    # google_search is a pre-built tool which allows the agent to perform Google searches
    tools=[google_search],
)

code_writer = LlmAgent(
    name="code_writer_agent",
    model="gemini-2.5-pro",  # Use powerful model for code writing
    description="Writes Python code based on specifications.",
    instruction="You are an expert Python programmer. Write clean, documented code.",
)

# Wrap workers as tools
search_tool = agent_tool.AgentTool(agent=web_searcher)
code_tool = agent_tool.AgentTool(agent=code_writer)

# Define manager agent
project_manager = LlmAgent(
    name="project_manager",
    model="gemini-2.5-pro",  # Use powerful model for manager
    instruction="""You are a project manager. 
    Break down user requests into tasks and delegate:
    - Use web_search_agent to research information
    - Use code_writer_agent to write code
    
    Coordinate the work and provide final results.""",
    tools=[search_tool, code_tool],
)

root_agent = project_manager

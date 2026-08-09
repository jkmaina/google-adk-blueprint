# filesystem_agent.py - Basic MCP filesystem integration
import os
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

# Define secure file access path
ALLOWED_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

root_agent = LlmAgent(
    model='gemini-3.5-flash',
    name='filesystem_assistant',
    instruction=f'''
    Help users manage files in the allowed directory: {ALLOWED_PATH}
    You can list files, read content, and provide file information.
    Always respect security boundaries and only access allowed paths.
    ''',
    tools=[
        McpToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command='npx',
                    args=[
                        '-y',
                        '@modelcontextprotocol/server-filesystem',
                        os.path.abspath(ALLOWED_PATH)
                    ]
                ),
                timeout=10
            ),
            # Filter tools for security
            tool_filter=[
                'list_directory',
                'read_file',
                'get_file_info',
                'search_files'
            ]
        )
    ]
)

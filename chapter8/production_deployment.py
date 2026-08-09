# production_deployment.py - Production-ready MCP agent deployment
import os
import logging
from typing import Optional
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams,
    SseConnectionParams
)
from mcp import StdioServerParameters

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ProductionMCPAgent:
    """
    Production-ready MCP agent with comprehensive error handling,
    monitoring, and security features.
    """
    
    def __init__(self):
        self.environment = os.getenv('ENVIRONMENT', 'development')
        self.is_production = self.environment == 'production'
        self._validate_environment()
    
    def _validate_environment(self):
        """Validate required environment variables."""
        required_vars = ['GOOGLE_CLOUD_PROJECT']
        
        if self.is_production:
            required_vars.extend([
                'MCP_SERVER_URL',
                'MCP_AUTH_TOKEN',
                'ALLOWED_DOCUMENTS_PATH'
            ])
        
        missing_vars = [var for var in required_vars if not os.getenv(var)]
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {missing_vars}")
    
    def _get_filesystem_connection(self) -> Optional[StdioConnectionParams]:
        """Get filesystem MCP connection based on environment."""
        if self.is_production:
            # In production, use restricted path
            allowed_path = os.getenv('ALLOWED_DOCUMENTS_PATH', '/app/documents')
        else:
            # In development, use local path
            allowed_path = os.path.join(os.getcwd(), 'data')
        
        # Ensure path exists
        os.makedirs(allowed_path, exist_ok=True)
        
        return StdioConnectionParams(
            server_params=StdioServerParameters(
                command='npx',
                args=[
                    '-y',
                    '@modelcontextprotocol/server-filesystem',
                    allowed_path
                ],
                env={'NODE_ENV': self.environment}
            ),
            timeout=30 if self.is_production else 10
        )
    
    def _get_remote_connection(self) -> Optional[SseConnectionParams]:
        """Get remote MCP server connection for production."""
        if not self.is_production:
            return None
        
        server_url = os.getenv('MCP_SERVER_URL')
        auth_token = os.getenv('MCP_AUTH_TOKEN')
        
        if not server_url or not auth_token:
            logger.warning("Remote MCP server not configured")
            return None
        
        return SseConnectionParams(
            url=server_url,
            headers={
                'Authorization': f'Bearer {auth_token}',
                'X-Environment': self.environment,
                'X-Agent-Version': '1.0.0'
            }
        )
    
    def _create_monitoring_toolset(self) -> Optional[McpToolset]:
        """Create monitoring and observability toolset."""
        if not self.is_production:
            return None
        
        monitoring_url = os.getenv('MONITORING_MCP_URL')
        if not monitoring_url:
            return None
        
        return McpToolset(
            connection_params=SseConnectionParams(
                url=monitoring_url,
                headers={
                    'Authorization': f"Bearer {os.getenv('MONITORING_TOKEN')}"
                }
            ),
            tool_filter=['log_metric', 'create_alert', 'health_check']
        )
    
    def create_agent(self) -> LlmAgent:
        """Create production-ready agent with all necessary tools."""
        tools = []
        
        # Filesystem access
        fs_connection = self._get_filesystem_connection()
        if fs_connection:
            filesystem_toolset = McpToolset(
                connection_params=fs_connection,
                tool_filter=[
                    'read_file',
                    'list_directory', 
                    'get_file_info',
                    'search_files'
                    # Note: write operations disabled for security
                ]
            )
            tools.append(filesystem_toolset)
            logger.info("✅ Filesystem tools configured")
        
        # Remote MCP services (production only)
        remote_connection = self._get_remote_connection()
        if remote_connection:
            remote_toolset = McpToolset(
                connection_params=remote_connection,
                tool_filter=os.getenv('REMOTE_TOOL_FILTER', '').split(',')
            )
            tools.append(remote_toolset)
            logger.info("✅ Remote MCP tools configured")
        
        # Monitoring tools (production only)
        monitoring_toolset = self._create_monitoring_toolset()
        if monitoring_toolset:
            tools.append(monitoring_toolset)
            logger.info("✅ Monitoring tools configured")
        
        # Build environment-specific instructions
        base_instruction = """
        You are a production enterprise assistant with secure access to company resources.
        
        SECURITY REQUIREMENTS:
        - Only access files within allowed directories
        - Never expose sensitive information in responses
        - Log all data access attempts
        - Validate all user inputs
        
        OPERATIONAL REQUIREMENTS:
        - Provide clear, accurate responses
        - Cite sources for all information
        - Handle errors gracefully
        - Monitor performance metrics
        """
        
        if self.is_production:
            instruction = base_instruction + """
            
            PRODUCTION MODE:
            - All actions are logged and monitored
            - Strict security policies are enforced
            - Performance SLAs must be maintained
            """
        else:
            instruction = base_instruction + """
            
            DEVELOPMENT MODE:
            - Enhanced debugging information available
            - Relaxed security for testing
            - Performance monitoring optional
            """
        
        agent = LlmAgent(
            model=os.getenv('MODEL_NAME', 'gemini-3.5-flash'),
            name=f'production_agent_{self.environment}',
            instruction=instruction.strip(),
            tools=tools
        )
        
        logger.info(f"✅ Agent created for {self.environment} environment with {len(tools)} toolsets")
        return agent

# Health check function for Kubernetes
def health_check() -> dict:
    """Health check endpoint for container orchestration."""
    try:
        # Basic environment validation
        agent_factory = ProductionMCPAgent()
        
        return {
            'status': 'healthy',
            'environment': agent_factory.environment,
            'timestamp': os.times(),
            'version': '1.0.0'
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': os.times()
        }

# Graceful shutdown handler
def shutdown_handler():
    """Handle graceful shutdown of MCP connections."""
    logger.info("Shutting down MCP agent...")
    # Add cleanup logic here
    logger.info("Shutdown complete")

# Create the agent
try:
    agent_factory = ProductionMCPAgent()
    root_agent = agent_factory.create_agent()
    logger.info("🚀 Production MCP agent ready")
except Exception as e:
    logger.error(f"❌ Failed to create agent: {e}")
    raise

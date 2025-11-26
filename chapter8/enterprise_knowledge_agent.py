# enterprise_knowledge_agent.py - Advanced MCP integration example
import os
from typing import Dict, List, Optional
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams, 
    SseConnectionParams
)
from mcp import StdioServerParameters

try:
    from toolbox_core import ToolboxSyncClient
    TOOLBOX_AVAILABLE = True
except ImportError:
    TOOLBOX_AVAILABLE = False
    print("Warning: toolbox-core not installed. Database features will be disabled.")

class EnterpriseKnowledgeAgent:
    """
    Enterprise-grade knowledge agent with multiple MCP integrations.
    
    Features:
    - File system access for document management
    - Database connectivity via MCP Toolbox
    - Web scraping capabilities
    - Configurable security and access controls
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.tools = []
        self._validate_config()
        self._setup_tools()
    
    def _validate_config(self):
        """Validate configuration parameters."""
        required_keys = ['documents_path']
        for key in required_keys:
            if key not in self.config:
                raise ValueError(f"Missing required config key: {key}")
        
        # Ensure documents path exists and is secure
        docs_path = self.config['documents_path']
        if not os.path.exists(docs_path):
            os.makedirs(docs_path, exist_ok=True)
            print(f"Created documents directory: {docs_path}")
    
    def _setup_tools(self):
        """Initialize all MCP tools based on configuration."""
        
        # File system access
        if self.config.get('enable_filesystem', True):
            self._setup_filesystem_tools()
        
        # Database access via MCP Toolbox
        if self.config.get('enable_database', False) and TOOLBOX_AVAILABLE:
            self._setup_database_tools()
        
        # Web scraping capabilities
        if self.config.get('enable_web_scraping', False):
            self._setup_web_scraping_tools()
        
        # Google Maps integration
        if self.config.get('enable_maps', False):
            self._setup_maps_tools()
    
    def _setup_filesystem_tools(self):
        """Setup secure file system access."""
        filesystem_toolset = McpToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command='npx',
                    args=[
                        '-y',
                        '@modelcontextprotocol/server-filesystem',
                        self.config['documents_path']
                    ]
                ),
                timeout=self.config.get('filesystem_timeout', 30)
            ),
            tool_filter=self.config.get('filesystem_tools', [
                'read_file', 
                'list_directory', 
                'search_files',
                'get_file_info'
            ])
        )
        self.tools.append(filesystem_toolset)
        print(f"✅ Filesystem tools enabled for: {self.config['documents_path']}")
    
    def _setup_database_tools(self):
        """Setup database connectivity via MCP Toolbox."""
        try:
            toolbox = ToolboxSyncClient(
                self.config['toolbox_url'],
                auth_token=self.config.get('toolbox_auth_token')
            )
            
            # Load configured toolsets
            for toolset_name in self.config.get('database_toolsets', []):
                try:
                    db_tools = toolbox.load_toolset(toolset_name)
                    self.tools.extend(db_tools)
                    print(f"✅ Database toolset loaded: {toolset_name}")
                except Exception as e:
                    print(f"❌ Failed to load toolset {toolset_name}: {e}")
                    
        except Exception as e:
            print(f"❌ Database setup failed: {e}")
    
    def _setup_web_scraping_tools(self):
        """Setup web scraping via remote MCP server."""
        web_scraper_toolset = McpToolset(
            connection_params=SseConnectionParams(
                url=self.config['web_scraper_url'],
                headers={
                    'Authorization': f"Bearer {self.config.get('api_token', '')}"
                }
            ),
            tool_filter=self.config.get('web_scraper_tools', [
                'load_web_page',
                'search_web',
                'extract_content'
            ])
        )
        self.tools.append(web_scraper_toolset)
        print(f"✅ Web scraping tools enabled: {self.config['web_scraper_url']}")
    
    def _setup_maps_tools(self):
        """Setup Google Maps integration."""
        maps_api_key = self.config.get('google_maps_api_key') or os.getenv('GOOGLE_MAPS_API_KEY')
        if not maps_api_key:
            print("❌ Google Maps API key not found. Maps features disabled.")
            return
        
        maps_toolset = McpToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command='npx',
                    args=['-y', '@modelcontextprotocol/server-google-maps'],
                    env={'GOOGLE_MAPS_API_KEY': maps_api_key}
                )
            ),
            tool_filter=self.config.get('maps_tools', [
                'get_directions',
                'find_place_by_id',
                'search_places'
            ])
        )
        self.tools.append(maps_toolset)
        print("✅ Google Maps tools enabled")
    
    def create_agent(self) -> LlmAgent:
        """Create the configured enterprise knowledge agent."""
        
        # Build comprehensive instruction based on enabled features
        instruction_parts = [
            "You are an enterprise knowledge assistant with access to:"
        ]
        
        if self.config.get('enable_filesystem'):
            instruction_parts.append("- Company documents and files")
        
        if self.config.get('enable_database') and TOOLBOX_AVAILABLE:
            instruction_parts.append("- Internal databases and knowledge bases")
        
        if self.config.get('enable_web_scraping'):
            instruction_parts.append("- Web scraping capabilities for research")
        
        if self.config.get('enable_maps'):
            instruction_parts.append("- Location and mapping services")
        
        instruction_parts.extend([
            "",
            "Help users find information, generate reports, and answer questions",
            "using all available data sources. Always:",
            "- Cite your sources and provide context",
            "- Ensure data security and privacy",
            "- Validate information accuracy",
            "- Respect access controls and permissions"
        ])
        
        return LlmAgent(
            model=self.config.get('model', 'gemini-2.0-flash'),
            name=self.config.get('agent_name', 'enterprise_knowledge_agent'),
            instruction='\n'.join(instruction_parts),
            tools=self.tools
        )
    
    def get_tool_count(self) -> int:
        """Get the total number of tools available."""
        return len(self.tools)
    
    def get_enabled_features(self) -> List[str]:
        """Get list of enabled features."""
        features = []
        if self.config.get('enable_filesystem'):
            features.append('filesystem')
        if self.config.get('enable_database') and TOOLBOX_AVAILABLE:
            features.append('database')
        if self.config.get('enable_web_scraping'):
            features.append('web_scraping')
        if self.config.get('enable_maps'):
            features.append('maps')
        return features

# Example configurations for different deployment scenarios

# Development configuration
DEV_CONFIG = {
    'documents_path': './data/documents',
    'enable_filesystem': True,
    'enable_database': False,
    'enable_web_scraping': False,
    'enable_maps': False,
    'filesystem_timeout': 10,
    'agent_name': 'dev_knowledge_agent'
}

# Production configuration
PROD_CONFIG = {
    'documents_path': '/app/documents',
    'enable_filesystem': True,
    'enable_database': True,
    'enable_web_scraping': True,
    'enable_maps': True,
    'toolbox_url': 'https://toolbox.company.com:5000',
    'toolbox_auth_token': os.getenv('TOOLBOX_AUTH_TOKEN'),
    'database_toolsets': ['knowledge-base', 'analytics-db'],
    'web_scraper_url': 'https://scraper.company.com/mcp',
    'api_token': os.getenv('ENTERPRISE_API_TOKEN'),
    'google_maps_api_key': os.getenv('GOOGLE_MAPS_API_KEY'),
    'filesystem_timeout': 30,
    'agent_name': 'enterprise_knowledge_agent',
    'model': 'gemini-2.0-flash'
}

# Create agent based on environment
def create_knowledge_agent(environment: str = 'development') -> LlmAgent:
    """Factory function to create knowledge agent for different environments."""
    
    config = DEV_CONFIG if environment == 'development' else PROD_CONFIG
    
    print(f"Creating knowledge agent for {environment} environment...")
    knowledge_system = EnterpriseKnowledgeAgent(config)
    
    print(f"Enabled features: {', '.join(knowledge_system.get_enabled_features())}")
    print(f"Total tools available: {knowledge_system.get_tool_count()}")
    
    return knowledge_system.create_agent()

# Default export for ADK
root_agent = create_knowledge_agent(
    environment=os.getenv('ENVIRONMENT', 'development')
)

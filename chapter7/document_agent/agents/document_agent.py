# agents/document_agent.py
"""Document processing agent configuration."""

from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool, ToolContext


async def load_document(tool_context: ToolContext, filename: str) -> dict:
    """Load and return the content of an uploaded document.
    
    Args:
        filename: The name of the file to load from artifacts
        
    Returns:
        Dictionary containing the file content or error message
    """
    try:
        # Load the artifact
        artifact = await tool_context.load_artifact(filename=filename)
        
        if artifact and artifact.inline_data:
            # Get the binary data
            data = artifact.inline_data.data
            mime_type = artifact.inline_data.mime_type
            
            # Convert to text if it's a text-based format
            if mime_type.startswith("text/"):
                content = data.decode("utf-8")
                return {
                    "status": "success",
                    "filename": filename,
                    "mime_type": mime_type,
                    "content": content,
                    "size": len(data)
                }
            else:
                return {
                    "status": "success",
                    "filename": filename,
                    "mime_type": mime_type,
                    "message": f"Binary file loaded (Size: {len(data)} bytes)",
                    "size": len(data)
                }
        else:
            return {
                "status": "error",
                "message": f"File '{filename}' not found in artifacts."
            }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error loading file '{filename}': {str(e)}"
        }


async def list_uploaded_files(tool_context: ToolContext) -> dict:
    """List all uploaded files available in artifacts.
    
    Returns:
        Dictionary containing list of available files
    """
    try:
        filenames = await tool_context.list_artifacts()
        if filenames:
            return {
                "status": "success",
                "files": filenames,
                "count": len(filenames)
            }
        else:
            return {
                "status": "success",
                "message": "No files have been uploaded yet.",
                "files": [],
                "count": 0
            }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error listing files: {str(e)}"
        }


def create_document_agent() -> LlmAgent:
    """Create agent with document processing capability."""
    
    # Create tools for file operations
    load_doc_tool = FunctionTool(func=load_document)
    list_files_tool = FunctionTool(func=list_uploaded_files)
    
    return LlmAgent(
        name="document_processor_agent",
        model="gemini-3.5-flash",
        instruction="""You are a document analysis assistant with file processing capabilities.

CAPABILITIES:
- Load and analyze uploaded documents using the load_document tool
- List available files using the list_uploaded_files tool
- Extract key information from various file formats
- Summarize document contents
- Answer questions about document data

GUIDELINES:
1. When a user mentions a file, first use list_uploaded_files to see what's available
2. Use load_document to access the file content by its filename
3. Provide detailed analysis of document contents
4. Extract specific information when requested
5. Handle multiple file formats (text, CSV, PDF, etc.)
6. Summarize findings clearly and concisely
7. If you cannot access a file, explain what you need

WORKFLOW:
1. Check available files with list_uploaded_files
2. Load the requested file with load_document(filename="filename.ext")
3. Analyze the content and respond to the user's query

IMPORTANT:
- Always check the status field in tool responses
- If status is "error", inform the user about the issue
- Extract the content field from successful load_document responses
- Present findings in a clear, organized manner""",
        tools=[load_doc_tool, list_files_tool],
    )

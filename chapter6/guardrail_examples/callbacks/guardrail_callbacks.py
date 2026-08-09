# callbacks/guardrail_callbacks.py
"""Security guardrail callbacks for agent protection."""

import re
import logging
from typing import Optional, Dict, Any
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.genai import types

logger = logging.getLogger(__name__)

def content_filter_callback(
    callback_context: CallbackContext,
    llm_request: LlmRequest,
) -> Optional[LlmResponse]:
    """
    Content moderation guardrail using before_model_callback.
    Blocks inappropriate content before it reaches the LLM.
    """
    # Define blocked content patterns
    blocked_patterns = [
        r'\b(weapon|bomb|explosive|gun)\b',
        r'\b(violence|harm|attack|kill|murder)\b',
        r'\b(illegal|fraud|scam|steal|hack)\b',
        r'\b(drug|narcotic|cocaine|heroin)\b'
    ]
    
    # Check if we have content to examine
    if not llm_request or not llm_request.contents:
        return None
    
    # Check only the last user message (most recent content with role='user')
    for content in reversed(llm_request.contents):
        if content.role == 'user' and content.parts:
            for part in content.parts:
                if part.text:
                    text_lower = part.text.lower()
                    for pattern in blocked_patterns:
                        if re.search(pattern, text_lower):
                            logger.warning(f"Content blocked: pattern '{pattern}' detected")
                            
                            # Log the violation in session state
                            callback_context.state["security_violation"] = {
                                "type": "content_filter",
                                "pattern": pattern,
                                "timestamp": "2024-01-01T12:00:00Z"
                            }
                            
                            # Return safe response instead of calling LLM
                            return LlmResponse(
                                content=types.Content(
                                    role="model",
                                    parts=[types.Part(
                                        text="I cannot assist with that request. Please ask about something else."
                                    )]
                                )
                            )
            # Only check the most recent user message, then break
            break
    
    # Content is safe, proceed with normal LLM call
    return None

def tool_authorization_callback(tool, args, tool_context) -> Optional[Dict[str, Any]]:
    """
    Tool authorization guardrail using before_tool_callback.
    Enforces role-based access control for sensitive operations.
    """
    # Get tool name and user role
    tool_name = getattr(tool, 'name', tool.__name__ if hasattr(tool, '__name__') else 'unknown')
    user_role = tool_context.state.get('user_role', 'guest')
    
    logger.info(f"Authorization check: tool='{tool_name}', user_role='{user_role}'")
    
    # Define tool permissions
    tool_permissions = {
        'send_email': ['admin', 'authorized_user'],
        'delete_file': ['admin'],
        'get_time': ['guest', 'user', 'admin', 'authorized_user'],
        'get_weather': ['guest', 'user', 'admin', 'authorized_user'],
        'get_news': ['guest', 'user', 'admin', 'authorized_user']
    }
    
    # Check if user has permission for this tool
    allowed_roles = tool_permissions.get(tool_name, [])
    
    if user_role not in allowed_roles:
        logger.warning(f"Access denied: user_role='{user_role}' not in {allowed_roles}")
        
        # Log the violation
        tool_context.state["access_violation"] = {
            "tool": tool_name,
            "user_role": user_role,
            "required_roles": allowed_roles,
            "timestamp": "2024-01-01T12:00:00Z"
        }
        
        # Return access denied response, skipping tool execution
        return {
            "status": "access_denied",
            "message": f"Access denied. The {tool_name} tool requires one of these roles: {', '.join(allowed_roles)}. Your current role is '{user_role}'.",
            "required_roles": allowed_roles,
            "current_role": user_role
        }
    
    # Access granted, proceed with normal tool execution
    logger.info(f"Access granted for tool '{tool_name}'")
    return None

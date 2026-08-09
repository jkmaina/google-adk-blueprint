# callbacks/logging_callbacks.py
"""Logging callbacks for comprehensive agent monitoring."""

import logging
import time

from google.adk.agents.callback_context import CallbackContext
from google.adk.tools.tool_context import ToolContext

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def before_agent_logging(callback_context: CallbackContext):
    """Log agent execution start."""
    callback_context.state["execution_start"] = time.time()
    logger.info(f"[{callback_context.invocation_id}] Agent starting: {callback_context.agent_name}")
    return None

def after_agent_logging(callback_context: CallbackContext):
    """Log agent execution completion."""
    duration = time.time() - callback_context.state.get("execution_start", time.time())
    logger.info(f"[{callback_context.invocation_id}] Agent completed: {callback_context.agent_name}")
    logger.info(f"Execution duration: {duration:.2f}s")
    return None

def before_model_logging(callback_context: CallbackContext, llm_request):
    """Log LLM requests."""
    logger.info(f"[{callback_context.invocation_id}] LLM Request to model: {llm_request.model}")
    if hasattr(llm_request, 'contents') and llm_request.contents:
        logger.info(f"Messages: {len(llm_request.contents)} messages")
    return None

def after_model_logging(callback_context: CallbackContext, llm_response):
    """Log LLM responses."""
    logger.info(f"[{callback_context.invocation_id}] LLM Response received")
    if llm_response.content and llm_response.content.parts:
        for i, part in enumerate(llm_response.content.parts):
            if part.text:
                logger.info(f"Text: {part.text[:100]}...")
            elif part.function_call:
                logger.info(f"Function call: {part.function_call.name}")
    return None

def before_tool_logging(tool, args: dict, tool_context: ToolContext):
    """Log tool execution attempts."""
    tool_name = tool.name if hasattr(tool, 'name') else str(tool)
    logger.info(f"[{tool_context.invocation_id}] Tool execution: {tool_name}")
    logger.info("Tool argument names: %s", sorted(args))
    tool_usage = tool_context.state.get("tool_usage", {})
    tool_usage[tool_name] = tool_usage.get(tool_name, 0) + 1
    tool_context.state["tool_usage"] = tool_usage
    return None

def after_tool_logging(tool, args: dict, tool_context: ToolContext, tool_response):
    """Log tool execution results."""
    tool_name = tool.name if hasattr(tool, 'name') else str(tool)
    logger.info(f"[{tool_context.invocation_id}] Tool result: {tool_name}")
    if isinstance(tool_response, dict):
        logger.info("Tool response fields: %s", sorted(tool_response))
    return None

# analyzers/event_analyzer.py
"""Advanced event analysis and processing."""

from typing import List, Dict, Any, Optional
from google.adk.events import Event, EventActions
from google.genai import types

class EventAnalyzer:
    """Analyze event patterns and extract insights."""
    
    def __init__(self):
        self.conversation_flow: List[Dict[str, Any]] = []
        self.tool_usage_patterns: Dict[str, List[Dict]] = {}
        self.state_evolution: List[Dict[str, Any]] = []
    
    def analyze_conversation_flow(self, events: List[Event]) -> Dict[str, Any]:
        """Analyze the flow of conversation."""
        flow_analysis = {
            "total_turns": 0,
            "user_messages": 0,
            "agent_responses": 0,
            "tool_interactions": 0,
            "conversation_pattern": []
        }
        
        current_turn = {"user_input": None, "agent_actions": [], "final_response": None}
        
        for event in events:
            if event.author == "user":
                # New conversation turn
                if current_turn["user_input"] is not None:
                    flow_analysis["conversation_pattern"].append(current_turn)
                    current_turn = {"user_input": None, "agent_actions": [], "final_response": None}
                
                current_turn["user_input"] = self._extract_text_content(event)
                flow_analysis["user_messages"] += 1
                
            elif "agent" in event.author.lower():
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.function_call:
                            current_turn["agent_actions"].append({
                                "type": "tool_call",
                                "tool": part.function_call.name,
                                "args": part.function_call.args
                            })
                            flow_analysis["tool_interactions"] += 1
                        elif part.function_response:
                            current_turn["agent_actions"].append({
                                "type": "tool_response",
                                "tool": part.function_response.name,
                                "result": part.function_response.response
                            })
                        elif part.text and event.is_final_response():
                            current_turn["final_response"] = part.text
                            flow_analysis["agent_responses"] += 1
        
        # Add final turn
        if current_turn["user_input"] is not None:
            flow_analysis["conversation_pattern"].append(current_turn)
        
        flow_analysis["total_turns"] = len(flow_analysis["conversation_pattern"])
        
        return flow_analysis
    
    def analyze_tool_usage(self, events: List[Event]) -> Dict[str, Any]:
        """Analyze tool usage patterns."""
        tool_analysis = {
            "tools_used": set(),
            "tool_call_sequence": [],
            "tool_success_rate": {},
            "tool_response_times": {}
        }
        
        tool_calls = {}  # Track pending tool calls
        
        for event in events:
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.function_call:
                        tool_name = part.function_call.name
                        tool_analysis["tools_used"].add(tool_name)
                        tool_analysis["tool_call_sequence"].append({
                            "tool": tool_name,
                            "timestamp": event.timestamp,
                            "args": part.function_call.args
                        })
                        tool_calls[tool_name] = event.timestamp
                        
                    elif part.function_response:
                        tool_name = part.function_response.name
                        if tool_name in tool_calls:
                            response_time = event.timestamp - tool_calls[tool_name]
                            if tool_name not in tool_analysis["tool_response_times"]:
                                tool_analysis["tool_response_times"][tool_name] = []
                            tool_analysis["tool_response_times"][tool_name].append(response_time)
                            
                            # Check success
                            response = part.function_response.response
                            success = isinstance(response, dict) and response.get("status") == "success"
                            if tool_name not in tool_analysis["tool_success_rate"]:
                                tool_analysis["tool_success_rate"][tool_name] = {"success": 0, "total": 0}
                            tool_analysis["tool_success_rate"][tool_name]["total"] += 1
                            if success:
                                tool_analysis["tool_success_rate"][tool_name]["success"] += 1
        
        # Convert set to list for JSON serialization
        tool_analysis["tools_used"] = list(tool_analysis["tools_used"])
        
        return tool_analysis
    
    def analyze_state_changes(self, events: List[Event]) -> Dict[str, Any]:
        """Analyze state evolution throughout conversation."""
        state_analysis = {
            "total_state_changes": 0,
            "state_keys_modified": set(),
            "state_evolution": [],
            "state_prefixes": {"app": 0, "user": 0, "temp": 0, "session": 0}
        }
        
        current_state = {}
        
        for event in events:
            if event.actions and event.actions.state_delta:
                state_analysis["total_state_changes"] += 1
                
                # Apply state delta
                for key, value in event.actions.state_delta.items():
                    current_state[key] = value
                    state_analysis["state_keys_modified"].add(key)
                    
                    # Analyze prefix
                    if ":" in key:
                        prefix = key.split(":")[0]
                        if prefix in state_analysis["state_prefixes"]:
                            state_analysis["state_prefixes"][prefix] += 1
                    else:
                        state_analysis["state_prefixes"]["session"] += 1
                
                # Record state snapshot
                state_analysis["state_evolution"].append({
                    "timestamp": event.timestamp,
                    "event_id": event.id,
                    "changes": event.actions.state_delta.copy(),
                    "state_snapshot": current_state.copy()
                })
        
        # Convert set to list
        state_analysis["state_keys_modified"] = list(state_analysis["state_keys_modified"])
        
        return state_analysis
    
    def _extract_text_content(self, event: Event) -> Optional[str]:
        """Extract text content from event."""
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    return part.text
        return None
    
    def generate_comprehensive_report(self, events: List[Event]) -> Dict[str, Any]:
        """Generate comprehensive analysis report."""
        return {
            "conversation_flow": self.analyze_conversation_flow(events),
            "tool_usage": self.analyze_tool_usage(events),
            "state_changes": self.analyze_state_changes(events),
            "event_count": len(events),
            "duration": events[-1].timestamp - events[0].timestamp if events else 0
        }
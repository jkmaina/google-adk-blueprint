# utils/event_logger.py
"""Comprehensive event logging utilities."""

import json
from datetime import datetime
from typing import Any, Dict, List

from colorama import Fore, Style, init
from google.adk.events import Event

# Initialize colorama for colored output
init(autoreset=True)

class EventLogger:
    """Logger for detailed event analysis."""
    
    def __init__(self):
        self.events: List[Event] = []
        self.event_stats = {
            "total_events": 0,
            "by_author": {},
            "by_type": {},
            "tool_calls": 0,
            "tool_responses": 0,
            "state_changes": 0
        }
    
    def log_event(self, event: Event) -> None:
        """Log and analyze a single event."""
        self.events.append(event)
        self.event_stats["total_events"] += 1
        
        # Track by author
        author = event.author
        self.event_stats["by_author"][author] = self.event_stats["by_author"].get(author, 0) + 1
        
        # Analyze event content
        self._analyze_event_content(event)
        
        # Display event
        self._display_event(event)
    
    def _analyze_event_content(self, event: Event) -> None:
        """Analyze event content and update statistics."""
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    self.event_stats["by_type"]["text"] = self.event_stats["by_type"].get("text", 0) + 1
                elif part.function_call:
                    self.event_stats["tool_calls"] += 1
                    self.event_stats["by_type"]["function_call"] = self.event_stats["by_type"].get("function_call", 0) + 1
                elif part.function_response:
                    self.event_stats["tool_responses"] += 1
                    self.event_stats["by_type"]["function_response"] = self.event_stats["by_type"].get("function_response", 0) + 1
        
        # Check for state changes
        if event.actions and event.actions.state_delta:
            self.event_stats["state_changes"] += 1
    
    def _display_event(self, event: Event) -> None:
        """Display event with color coding."""
        timestamp = datetime.fromtimestamp(event.timestamp).strftime("%H:%M:%S.%f")[:-3]
        
        # Color code by author
        if event.author == "user":
            color = Fore.CYAN
            icon = "👤"
        elif "agent" in event.author.lower():
            color = Fore.GREEN
            icon = "🤖"
        else:
            color = Fore.YELLOW
            icon = "⚙️"
        
        print(f"\n{color}{'='*60}")
        print(f"{icon} EVENT: {event.author} [{timestamp}]")
        print(f"ID: {event.id[:8]}... | Invocation: {event.invocation_id[:8]}...")
        
        if event.partial:
            print(f"{Fore.YELLOW}⚠️  PARTIAL EVENT")
        
        # Display content
        if event.content and event.content.parts:
            for i, part in enumerate(event.content.parts):
                if part.text:
                    print(f"{Fore.WHITE}💬 Text: {part.text}")
                elif part.function_call:
                    print(f"{Fore.MAGENTA}🔧 Tool Call: {part.function_call.name}")
                    print(f"   Args: {json.dumps(part.function_call.args, indent=2)}")
                elif part.function_response:
                    print(f"{Fore.BLUE}📋 Tool Response: {part.function_response.name}")
                    print(f"   Result: {json.dumps(part.function_response.response, indent=2)}")
        
        # Display actions
        if event.actions:
            if event.actions.state_delta:
                print(f"{Fore.YELLOW}🔄 State Changes: {json.dumps(event.actions.state_delta, indent=2)}")
            if event.actions.transfer_to_agent:
                print(f"{Fore.RED}↗️  Transfer to: {event.actions.transfer_to_agent}")
            if event.actions.escalate:
                print(f"{Fore.RED}⬆️  Escalate: {event.actions.escalate}")
            if event.actions.skip_summarization:
                print(f"{Fore.YELLOW}⏭️  Skip Summarization: {event.actions.skip_summarization}")
        
        if event.is_final_response():
            print(f"{Fore.GREEN}✅ FINAL RESPONSE")
        
        print(f"{color}{'='*60}{Style.RESET_ALL}")
    
    def print_summary(self) -> None:
        """Print comprehensive event analysis summary."""
        print(f"\n{Fore.CYAN}{'='*60}")
        print("📊 EVENT ANALYSIS SUMMARY")
        print(f"{'='*60}")
        
        print(f"{Fore.WHITE}Total Events: {self.event_stats['total_events']}")
        
        print(f"\n{Fore.YELLOW}Events by Author:")
        for author, count in self.event_stats["by_author"].items():
            print(f"  {author}: {count}")
        
        print(f"\n{Fore.YELLOW}Events by Type:")
        for event_type, count in self.event_stats["by_type"].items():
            print(f"  {event_type}: {count}")
        
        print(f"\n{Fore.YELLOW}Tool Activity:")
        print(f"  Tool Calls: {self.event_stats['tool_calls']}")
        print(f"  Tool Responses: {self.event_stats['tool_responses']}")
        
        print(f"\n{Fore.YELLOW}State Changes: {self.event_stats['state_changes']}")
        
        print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
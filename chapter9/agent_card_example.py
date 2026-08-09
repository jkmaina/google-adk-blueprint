#!/usr/bin/env python3
"""
Agent Card Example - Chapter 9
Demonstrates agent card creation, validation, and customization
"""

import json
from typing import Dict, List, Any
from dataclasses import dataclass, asdict
from datetime import datetime

@dataclass
class AgentSkill:
    """Represents a single agent skill/capability"""
    name: str
    description: str
    parameters: Dict[str, Any]
    returns: str

@dataclass
class AgentCard:
    """A2A Protocol compliant agent card structure"""
    name: str
    description: str
    version: str
    skills: List[AgentSkill]
    metadata: Dict[str, Any]
    endpoints: Dict[str, str]
    created_at: str = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow().isoformat()

class AgentCardBuilder:
    """Builder for creating and validating agent cards"""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """Reset builder to initial state"""
        self._name = None
        self._description = None
        self._version = "1.0.0"
        self._skills = []
        self._metadata = {}
        self._endpoints = {}
        return self
    
    def set_basic_info(self, name: str, description: str, version: str = "1.0.0"):
        """Set basic agent information"""
        self._name = name
        self._description = description
        self._version = version
        return self
    
    def add_skill(self, name: str, description: str, parameters: Dict[str, Any], returns: str):
        """Add a skill to the agent"""
        skill = AgentSkill(
            name=name,
            description=description,
            parameters=parameters,
            returns=returns
        )
        self._skills.append(skill)
        return self
    
    def add_metadata(self, key: str, value: Any):
        """Add metadata to the agent card"""
        self._metadata[key] = value
        return self
    
    def add_endpoint(self, name: str, url: str):
        """Add an endpoint to the agent card"""
        self._endpoints[name] = url
        return self
    
    def build(self) -> AgentCard:
        """Build and validate the agent card"""
        if not self._name or not self._description:
            raise ValueError("Agent name and description are required")
        
        return AgentCard(
            name=self._name,
            description=self._description,
            version=self._version,
            skills=self._skills,
            metadata=self._metadata,
            endpoints=self._endpoints
        )
    
    def to_json(self) -> str:
        """Convert agent card to JSON string"""
        card = self.build()
        return json.dumps(asdict(card), indent=2)

def create_weather_agent_card() -> AgentCard:
    """Create a complete weather agent card"""
    builder = AgentCardBuilder()
    
    card = (builder
        .set_basic_info(
            name="weather_agent",
            description="Provides comprehensive weather information and forecasts",
            # This is the example agent's application version, not its
            # ``google-adk`` dependency version.
            version="2.1.0"
        )
        .add_skill(
            name="get_current_weather",
            description="Get current weather conditions for a location",
            parameters={
                "location": {"type": "string", "required": True, "description": "City or location name"},
                "units": {"type": "string", "required": False, "default": "metric", "enum": ["metric", "imperial"]}
            },
            returns="Current weather conditions including temperature, humidity, and conditions"
        )
        .add_skill(
            name="get_forecast",
            description="Get weather forecast for specified number of days",
            parameters={
                "location": {"type": "string", "required": True},
                "days": {"type": "integer", "required": False, "default": 3, "min": 1, "max": 14}
            },
            returns="Weather forecast data for the specified period"
        )
        .add_metadata("category", "weather")
        .add_metadata("provider", "WeatherCorp")
        .add_metadata("rate_limit", "1000/hour")
        .add_metadata("authentication", "api_key")
        .add_endpoint("health", "/health")
        .add_endpoint("metrics", "/metrics")
        .add_endpoint("docs", "/docs")
        .build()
    )
    
    return card

def validate_agent_card(card_json: str) -> Dict[str, Any]:
    """Validate agent card structure and content"""
    try:
        card_data = json.loads(card_json)
        
        # Required fields validation
        required_fields = ["name", "description", "version", "skills"]
        missing_fields = [field for field in required_fields if field not in card_data]
        
        if missing_fields:
            return {
                "valid": False,
                "errors": [f"Missing required field: {field}" for field in missing_fields]
            }
        
        # Skills validation
        skills_errors = []
        for i, skill in enumerate(card_data.get("skills", [])):
            if not isinstance(skill, dict):
                skills_errors.append(f"Skill {i}: Must be an object")
                continue
                
            skill_required = ["name", "description", "parameters", "returns"]
            skill_missing = [field for field in skill_required if field not in skill]
            
            if skill_missing:
                skills_errors.append(f"Skill {i}: Missing fields {skill_missing}")
        
        if skills_errors:
            return {
                "valid": False,
                "errors": skills_errors
            }
        
        return {
            "valid": True,
            "message": "Agent card is valid",
            "skills_count": len(card_data.get("skills", [])),
            "version": card_data.get("version")
        }
        
    except json.JSONDecodeError as e:
        return {
            "valid": False,
            "errors": [f"Invalid JSON: {str(e)}"]
        }

def main():
    """Demonstrate agent card creation and validation"""
    print("Agent Card Creation and Validation Example")
    print("=" * 45)
    
    # Create weather agent card
    print("\n1. Creating Weather Agent Card...")
    weather_card = create_weather_agent_card()
    card_json = json.dumps(asdict(weather_card), indent=2)
    
    print("Generated Agent Card:")
    print(card_json)
    
    # Validate the card
    print("\n2. Validating Agent Card...")
    validation_result = validate_agent_card(card_json)
    
    print(f"Validation Result: {validation_result}")
    
    # Demonstrate builder pattern
    print("\n3. Using Builder Pattern...")
    builder = AgentCardBuilder()
    
    custom_card_json = (builder
        .set_basic_info("calculator", "Mathematical operations agent", "1.0.0")
        .add_skill("add", "Add two numbers", {"a": {"type": "number"}, "b": {"type": "number"}}, "Sum of a and b")
        .add_skill("multiply", "Multiply two numbers", {"a": {"type": "number"}, "b": {"type": "number"}}, "Product of a and b")
        .add_metadata("category", "math")
        .to_json()
    )
    
    print("Custom Calculator Agent Card:")
    print(custom_card_json)
    
    # Validate custom card
    custom_validation = validate_agent_card(custom_card_json)
    print(f"\nCustom Card Validation: {custom_validation}")

if __name__ == "__main__":
    main()

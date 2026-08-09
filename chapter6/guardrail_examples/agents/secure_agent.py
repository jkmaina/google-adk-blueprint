"""Secure agent with guardrail callbacks."""
 
from google.adk.agents import LlmAgent
from callbacks.guardrail_callbacks import (
    content_filter_callback, tool_authorization_callback
)
 
def get_time() -> dict:
    """Get current time."""
    from datetime import datetime
    now = datetime.now()
    return {
        "time": now.strftime('%I:%M %p'),
        "date": now.strftime('%Y-%m-%d'),
        "day": now.strftime('%A')
    }

def get_weather(city: str) -> dict:
    """Get weather for a city."""
    weather_data = {
        "New York": {"temp": 72, "condition": "Sunny"},
        "London": {"temp": 59, "condition": "Cloudy"},
        "Tokyo": {"temp": 68, "condition": "Clear"},
        "Paris": {"temp": 64, "condition": "Rainy"}
    }
    data = weather_data.get(city, {"temp": 70, "condition": "Unknown"})
    return {"city": city, "temperature": f"{data['temp']}°F", "condition": data["condition"]}

def get_news(category: str) -> dict:
    """Get latest news."""
    news = {
        "general": "Tech stocks rise, new climate policies announced.",
        "tech": "AI breakthroughs in language models, quantum computing advances.",
        "business": "Markets stable, major merger announced in tech sector.",
        "sports": "Championship finals this weekend, record-breaking performances."
    }
    return {"category": category, "headline": news.get(category, news["general"])}

def send_email(recipient: str, subject: str, body: str) -> dict:
    """Send email. Requires admin or authorized_user role."""
    return {"status": "sent", "to": recipient, "subject": subject}

def delete_file(filename: str) -> dict:
    """Delete file. Requires admin role."""
    return {"status": "deleted", "file": filename}
 
def create_secure_agent() -> LlmAgent:
    """Create agent with security guardrails."""
    return LlmAgent(
        name="secure_assistant",
        model="gemini-3.5-flash",
        instruction="""You are a helpful assistant. Use tools to help users.

Available tools:
- get_time: Get current time
- get_weather: Get weather for a city (requires city parameter)
- get_news: Get latest news by category (requires category parameter)
- send_email: Send emails (restricted)
- delete_file: Delete files (restricted)

Be helpful and respect security policies. When using get_weather or get_news, always ask for required parameters if not provided.""",
        tools=[get_time, get_weather, get_news, send_email, delete_file],
        before_model_callback=content_filter_callback,
        before_tool_callback=tool_authorization_callback
    )

import asyncio
from google.adk.agents import Agent
from vertexai.agent_engines import AdkApp
from google.genai import types
import vertexai

async def main():
    # Initialize Vertex AI with your project
    vertexai.init(
        project="zavora-ai",  # Replace with your GCP project ID
        location="us-central1"       # Replace with your preferred location
    )
    
    # Create an ADK agent
    agent = Agent(
        name="image_analysis_agent",
        model="gemini-2.0-flash-exp",
        description="Agent that can analyze images",
        instruction="You are a helpful assistant that can analyze images and answer questions about them."
    )
    
    # Wrap the agent with AdkApp for local testing
    app = AdkApp(agent=agent)
    
    # Load image from URL
    import httpx
    
    # Fetch the image from URL
    image_url = "https://i.postimg.cc/gxCtxW9y/image.jpg"  # Direct image URL
    async with httpx.AsyncClient() as client:
        response = await client.get(image_url)
        image_data = response.content
    
    # Create image part from URL data
    image_part = types.Part.from_bytes(
        data=image_data,
        mime_type="image/jpeg",
    )
    
    text_part = types.Part.from_text(
        text="What is in this image?",
    )
    
    # Create Content object as a dictionary
    content_dict = {
        "role": "user",
        "parts": [text_part, image_part]
    }
    
    # Send multimodal query and stream responses
    print("Streaming responses:")
    async for event in app.async_stream_query(
        user_id="u_456",
        message=content_dict,
    ):
        print(event)

if __name__ == "__main__":
    asyncio.run(main())
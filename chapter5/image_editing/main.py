import asyncio
from google.adk.agents import Agent
from vertexai.agent_engines import AdkApp
from google.genai import types
import vertexai
from pathlib import Path

# Initialize Vertex AI
vertexai.init(
    project="zavora-ai",  # Replace with your GCP project ID
    location="us-central1"
)

async def main():
    # Create agent using Gemini 2.5 Flash Image model
    agent = Agent(
        name="image_editor_agent",
        model="gemini-2.5-flash-image",  # The nano-banana model!
        description="Agent that can generate and edit images conversationally",
        instruction="""You are an expert image generation and editing assistant using Gemini 2.5 Flash Image.
        You can:
        1. Generate new images from text descriptions
        2. Edit existing images with natural language commands
        3. Make iterative refinements through conversation
        4. Maintain character consistency across edits
        
        When editing images, be creative and follow user instructions precisely."""
    )
    
    app = AdkApp(agent=agent)
    
    # Load the image you want to edit
    image_path = "generated_images/generated_image_1761019188.png"
    
    # Read the image
    with open(image_path, "rb") as f:
        image_data = f.read()
    
    # Create image part
    image_part = types.Part.from_bytes(
        data=image_data,
        mime_type="image/png"
    )
    
    # Create text prompt for editing
    text_part = types.Part.from_text(
        text="Add a plane flying in the sky above the mountains."
    )
    
    # Create multimodal content
    content_dict = {
        "role": "user",
        "parts": [text_part, image_part]
    }
    
    print("=== Editing image with Gemini 2.5 Flash Image ===")
    
    import base64
    import time
    
    image_saved = False
    
    # Stream the response
    async for event in app.async_stream_query(
        user_id="user_123",
        message=content_dict,
    ):
        # Debug: Check event structure
        print(f"Event type: {type(event)}")
        
        # Try to access content in different ways
        content = None
        if hasattr(event, 'content'):
            content = event.content
        elif isinstance(event, dict) and 'content' in event:
            content = event['content']
        
        if content:
            # Get parts
            parts = None
            if hasattr(content, 'parts'):
                parts = content.parts
            elif isinstance(content, dict) and 'parts' in content:
                parts = content['parts']
            
            if parts:
                for part in parts:
                    # Handle text
                    if hasattr(part, 'text') and part.text:
                        print(f"Response: {part.text}")
                    elif isinstance(part, dict) and 'text' in part:
                        print(f"Response: {part['text']}")
                    
                    # Handle inline_data (image)
                    inline_data = None
                    if hasattr(part, 'inline_data'):
                        inline_data = part.inline_data
                    elif isinstance(part, dict) and 'inline_data' in part:
                        inline_data = part['inline_data']
                    
                    if inline_data and not image_saved:
                        print("✓ Edited image received!")
                        
                        # Get image data
                        image_data = None
                        if hasattr(inline_data, 'data'):
                            image_data = inline_data.data
                        elif isinstance(inline_data, dict) and 'data' in inline_data:
                            image_data = inline_data['data']
                        
                        if image_data:
                            # Create output directory
                            output_dir = Path("edited_images")
                            output_dir.mkdir(exist_ok=True)
                            
                            timestamp = int(time.time())
                            output_path = output_dir / f"edited_{timestamp}.png"
                            
                            # Handle different data formats
                            try:
                                if isinstance(image_data, str):
                                    # Try to decode as base64
                                    image_data = base64.b64decode(image_data)
                                elif isinstance(image_data, bytes):
                                    # Already in bytes format, use as-is
                                    pass
                                else:
                                    print(f"Unknown image data type: {type(image_data)}")
                                    continue
                                
                                with open(output_path, "wb") as f:
                                    f.write(image_data)
                                
                                print(f"✓ Edited image saved to: {output_path}")
                                image_saved = True
                            except Exception as e:
                                print(f"Error saving image: {e}")
    
    if not image_saved:
        print("⚠ No image was found in the response")
    
    print("\n=== Done! ===")

if __name__ == "__main__":
    asyncio.run(main())
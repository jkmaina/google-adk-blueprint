import asyncio
from google.adk.agents import Agent
from google.adk.tools import FunctionTool
from vertexai.agent_engines import AdkApp
from vertexai.preview.vision_models import ImageGenerationModel
import vertexai

# Initialize Vertex AI
vertexai.init(
    project="zavora-ai",  # Replace with your GCP project ID
    location="us-central1"       # Replace with your preferred location
)

async def generate_image(prompt: str, tool_context) -> dict:
    """
    Generate an image based on a text prompt using Imagen 3.
    
    Args:
        prompt: Text description of the image to generate
        tool_context: ADK tool context for saving artifacts
        
    Returns:
        dict: Information about the generated image
    """
    try:
        # Load the Imagen 3 model
        model = ImageGenerationModel.from_pretrained("imagen-3.0-generate-001")
        
        # Generate the image
        response = model.generate_images(
            prompt=prompt,
            number_of_images=1,
            aspect_ratio="1:1",
            safety_filter_level="block_some",
            person_generation="allow_adult",
        )
        
        # Get the generated image
        image = response.images[0]
        
        # Save image locally
        from pathlib import Path
        import time
        
        # Create output directory if it doesn't exist
        output_dir = Path("generated_images")
        output_dir.mkdir(exist_ok=True)
        
        # Generate unique filename with timestamp
        timestamp = int(time.time())
        filename = f"generated_image_{timestamp}.png"
        filepath = output_dir / filename
        
        # Save the image
        image._pil_image.save(filepath)
        print(f"Image saved to: {filepath}")
        
        # Also save as artifact for ADK UI
        with open(filepath, "rb") as f:
            image_bytes = f.read()
            
        artifact = await tool_context.artifact_service.create(
            data=image_bytes,
            filename=filename,
            mime_type="image/png"
        )
        
        return {
            "status": "success",
            "message": f"Image generated and saved successfully to {filepath}",
            "filename": artifact.filename,
            "version": artifact.version,
            "local_path": str(filepath)
        }
        
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to generate image: {str(e)}"
        }

async def main():
    # Create the image generation tool
    image_tool = FunctionTool(func=generate_image)
    
    # Create an ADK agent with the image generation tool
    agent = Agent(
        name="image_generator_agent",
        model="gemini-2.0-flash-exp",
        description="Agent that can generate images from text descriptions",
        instruction="You are a helpful assistant that generates images based on user descriptions. Use the generate_image tool to create images.",
        tools=[image_tool]
    )
    
    # Wrap the agent with AdkApp for local testing
    app = AdkApp(agent=agent)
    
    # Send a query to generate an image
    print("Generating image...")
    async for event in app.async_stream_query(
        user_id="user_123",
        message="Generate a realistic image of a sunset over mountains with vibrant colors"
    ):
        print(event)

if __name__ == "__main__":
    asyncio.run(main())
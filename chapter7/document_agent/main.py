# main.py
"""Document processing agent application."""

import asyncio
import os

from agents.document_agent import create_document_agent
from google.adk.artifacts import InMemoryArtifactService
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types


async def setup_document_session():
    """Set up document processing session."""
    document_agent = create_document_agent()
    session_service = InMemorySessionService()
    artifact_service = InMemoryArtifactService()

    session = await session_service.create_session(
        app_name="document_processor_app",
        user_id="analyst_001",
        state={},
    )

    runner = Runner(
        agent=document_agent,
        app_name="document_processor_app",
        session_service=session_service,
        artifact_service=artifact_service,
    )

    return runner, session, artifact_service


async def upload_and_analyze(
    runner, session, artifact_service, file_path: str, analysis_request: str
):
    """Upload file as artifact and request analysis."""
    print(f"\n📄 Analyzing: {file_path}")

    if os.path.exists(file_path):
        # Read file content
        with open(file_path, "rb") as f:
            file_content = f.read()

        # Determine MIME type based on file extension
        file_ext = os.path.splitext(file_path)[1].lower()
        mime_type_map = {
            ".txt": "text/plain",
            ".pdf": "application/pdf",
            ".csv": "text/csv",
            ".json": "application/json",
            ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        }
        mime_type = mime_type_map.get(file_ext, "application/octet-stream")

        # Create artifact Part
        file_artifact = types.Part.from_bytes(data=file_content, mime_type=mime_type)

        # Save artifact using the service
        filename = os.path.basename(file_path)
        await artifact_service.save_artifact(
            app_name="document_processor_app",
            user_id="analyst_001",
            session_id=session.id,
            filename=filename,
            artifact=file_artifact,
        )

        # Create message referencing the artifact
        query = f"I have uploaded a file named '{filename}'. {analysis_request}"
        content_msg = types.Content(role="user", parts=[types.Part(text=query)])

        # Run the agent
        events = runner.run_async(
            user_id="analyst_001",
            session_id=session.id,
            new_message=content_msg,
        )

        print("\n🤖 Analysis Result:")
        async for event in events:
            if hasattr(event, "content") and event.content:
                if hasattr(event.content, "parts") and event.content.parts:
                    for part in event.content.parts:
                        if hasattr(part, "text") and part.text:
                            print(part.text)
    else:
        print(f"❌ File not found: {file_path}")


async def main():
    """Main document processing application."""
    print("🚀 Starting Document Processing Agent...")

    # Load environment variables from .env file
    from dotenv import load_dotenv

    load_dotenv()

    runner, session, artifact_service = await setup_document_session()

    # Example document analysis tasks
    analysis_tasks = [
        (
            "sample_files/sample_document.txt",
            "Please analyze this document and extract key information.",
        ),
        (
            "sample_files/sample_document.txt",
            "What is the pricing information mentioned in this document?",
        ),
        (
            "sample_files/sample_document.txt",
            "Extract all contact information from this file.",
        ),
        (
            "sample_files/data.csv",
            "Analyze this portfolio data CSV file. Provide a summary of the total portfolio value, number of holdings, and asset allocation by asset class.",
        ),
    ]

    for file_path, request in analysis_tasks:
        await upload_and_analyze(runner, session, artifact_service, file_path, request)
        print("\n" + "=" * 60)


if __name__ == "__main__":
    asyncio.run(main())

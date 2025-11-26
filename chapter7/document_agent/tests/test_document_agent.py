# tests/test_document_agent.py
"""Test suite for document processing agent."""

import asyncio
import os

from agents.document_agent import create_document_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

# Define sample file content for testing
SAMPLE_TXT_CONTENT = "This is a sample document with contact info: test@example.com"
SAMPLE_CSV_CONTENT = "id,name,value\n1,itemA,100\n2,itemB,200"


async def setup_test_session_with_artifacts(temp_dir):
    """Set up a test session and create mock artifacts."""
    agent = create_document_agent()
    session_service = InMemorySessionService()

    session = await session_service.create_session(
        app_name="test_doc_app", user_id="test_user", session_id="test_doc_session"
    )

    runner = Runner(
        agent=agent, app_name="test_doc_app", session_service=session_service
    )

    # Create mock artifact files
    txt_path = os.path.join(temp_dir, "sample.txt")
    csv_path = os.path.join(temp_dir, "data.csv")

    with open(txt_path, "w") as f:
        f.write(SAMPLE_TXT_CONTENT)

    with open(csv_path, "w") as f:
        f.write(SAMPLE_CSV_CONTENT)

    return runner, session, {"sample.txt": txt_path, "data.csv": csv_path}


async def test_document_analysis(tmpdir):
    """Test document analysis functionality."""
    runner, session, artifacts = await setup_test_session_with_artifacts(tmpdir)

    # Test query for text file
    query_txt = "Extract the email from the document 'sample.txt'."
    content_txt = types.Content(role="user", parts=[types.Part(text=query_txt)])

    print(f"Testing query: {query_txt}")

    events_txt = runner.run_async(
        user_id="test_user",
        session_id="test_doc_session",
        new_message=content_txt,
        # Pass artifact paths to simulate upload
        artifacts=[(artifacts["sample.txt"], "text/plain")],
    )

    async for event in events_txt:
        if event.is_final_response():
            response = event.content.parts[0].text
            print(f"Response: {response}")
            assert "test@example.com" in response
            print("✅ TXT analysis test passed!")
            break


if __name__ == "__main__":
    # Create a temporary directory for test artifacts
    import tempfile

    with tempfile.TemporaryDirectory() as tmpdir:
        asyncio.run(test_document_analysis(tmpdir))

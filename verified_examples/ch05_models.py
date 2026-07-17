"""Chapter 5 — call the stable Gemini Flash selector with service credentials."""

import asyncio

from google.adk import Agent

from adk_demo import MODEL, execute, trace


async def main() -> None:
    agent = Agent(
        name="model_specialist",
        model=MODEL,
        instruction="State which model selector powered this response in one sentence.",
    )
    trace("model", "Stable Gemini model selected", model=MODEL)
    result = await execute(agent, f"The configured selector is {MODEL}.", app_name="chapter_05")
    assert result["response"]


if __name__ == "__main__":
    asyncio.run(main())

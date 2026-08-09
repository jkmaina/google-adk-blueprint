"""Chapter 6 — observe a real model request through ADK 2.6.3 callbacks."""

import asyncio

from google.adk import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse

from adk_demo import MODEL, execute, trace


CALLBACKS: list[str] = []


def before_model(
    callback_context: CallbackContext, llm_request: LlmRequest
) -> LlmResponse | None:
    CALLBACKS.append(f"before_model:{callback_context.agent_name}")
    trace("callback", "before_model callback observed request", agent=callback_context.agent_name)
    return None


async def main() -> None:
    agent = Agent(
        name="observed_agent",
        model=MODEL,
        instruction="Reply with a short acknowledgement.",
        before_model_callback=before_model,
    )
    result = await execute(agent, "Emit an observable event.", app_name="chapter_06")
    assert result["response"] and CALLBACKS == ["before_model:observed_agent"]


if __name__ == "__main__":
    asyncio.run(main())

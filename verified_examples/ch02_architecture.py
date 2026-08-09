"""Chapter 2 — combine an LLM node and Python node in an ADK 2.6.3 graph."""

import asyncio

from google.adk import Agent, Workflow

from adk_demo import MODEL, execute, trace


def add_runtime_context(node_input: str) -> str:
    return f"{node_input}\nVerified by a deterministic Python workflow node."


async def main() -> None:
    architect = Agent(
        name="architect",
        model=MODEL,
        instruction="Explain the ADK Runner/Event/Session architecture in one sentence.",
        output_schema=str,
    )
    workflow = Workflow(
        name="architecture_graph",
        edges=[("START", architect, add_runtime_context)],
    )
    trace("graph", "ADK 2.6.3 Workflow built", edges=2)
    result = await execute(workflow, "Describe the runtime architecture.", app_name="chapter_02")
    assert "Verified" in result["response"]


if __name__ == "__main__":
    asyncio.run(main())

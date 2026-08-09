"""Chapter 12 — execute a model-backed ADK 2.6.3 delivery graph."""

import asyncio

from google.adk import Agent, Workflow

from adk_demo import MODEL, execute, trace


def add_acceptance_gate(node_input: str) -> str:
    return f"{node_input}\nAcceptance gate: API-key call, tests, and reader trace required."


async def main() -> None:
    planner = Agent(
        name="system_planner",
        model=MODEL,
        instruction="Produce a three-step plan for a small production ADK agent.",
        output_schema=str,
    )
    workflow = Workflow(
        name="delivery_graph",
        edges=[("START", planner, add_acceptance_gate)],
    )
    trace("plan", "Production delivery graph built", nodes=2)
    result = await execute(workflow, "Plan a grounded FAQ agent.", app_name="chapter_12")
    assert "Acceptance gate" in result["response"]


if __name__ == "__main__":
    asyncio.run(main())

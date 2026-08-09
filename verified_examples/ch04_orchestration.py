"""Chapter 4 — execute two model-backed branches in a graph workflow."""

import asyncio

from google.adk import Agent, Workflow
from google.adk.workflow import JoinNode

from adk_demo import MODEL, execute, trace


async def main() -> None:
    docs = Agent(
        name="docs_specialist",
        model=MODEL,
        instruction="Give one short benefit of explicit graph workflows.",
        output_schema=str,
    )
    reliability = Agent(
        name="reliability_specialist",
        model=MODEL,
        instruction="Give one short reliability benefit of typed workflow nodes.",
        output_schema=str,
    )
    research_join = JoinNode(
        name="research_join",
        description="Wait for both research branches before completing the graph.",
    )
    workflow = Workflow(
        name="parallel_research",
        edges=[
            ("START", docs, research_join),
            ("START", reliability, research_join),
        ],
        max_concurrency=2,
    )
    trace("graph", "Parallel ADK 2.6.3 graph built", branches=2)
    result = await execute(workflow, "Assess ADK workflows.", app_name="chapter_04")
    assert result["response"]


if __name__ == "__main__":
    asyncio.run(main())

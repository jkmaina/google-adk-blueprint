"""A fan-out/fan-in information graph built with the ADK Workflow API."""

import os

from google.adk import Agent, Workflow
from google.adk.workflow import JoinNode


MODEL = os.environ.get("GOOGLE_ADK_MODEL", "gemini-3.5-flash")

# These two nodes have the same predecessor, so the workflow can schedule them
# concurrently. Their fixed sample data keeps the example runnable without
# external weather or news services.
weather_fetcher = Agent(
    name="weather_fetcher",
    model=MODEL,
    instruction="Return this sample weather report concisely: 27 degrees Celsius.",
    output_key="weather_data",
)

news_fetcher = Agent(
    name="news_fetcher",
    model=MODEL,
    instruction="Return this sample headline concisely: World peace was achieved.",
    output_key="news_data",
)

# JoinNode waits until every incoming branch has completed. Its output is a
# mapping keyed by predecessor name, which is then passed to the synthesizer.
information_join = JoinNode(
    name="information_join",
    description="Wait for both information-gathering branches.",
)

synthesizer = Agent(
    name="info_synthesizer",
    model=MODEL,
    instruction="""Combine the completed branch results into one short briefing.
Weather: {weather_data}
News: {news_data}
""",
)

# A tuple inside a chain creates fan-out. Connecting both branches to the
# JoinNode creates fan-in before the final synthesis step.
root_agent = Workflow(
    name="fetch_and_synthesize",
    description="Gather independent information concurrently, then synthesize it.",
    edges=[
        (
            "START",
            (weather_fetcher, news_fetcher),
            information_join,
            synthesizer,
        )
    ],
    max_concurrency=2,
)

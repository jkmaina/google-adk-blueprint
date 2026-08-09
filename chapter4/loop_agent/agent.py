"""A bounded document-refinement cycle built with the ADK Workflow API."""

import os

from google.adk import Agent, Context, Event, Workflow
from google.adk.workflow import node


MODEL = os.environ.get("GOOGLE_ADK_MODEL", "gemini-3.5-flash")
MIN_REVIEWS = 3
MAX_REVIEWS = 5


@node
def initialize_refinement(ctx: Context, node_input: str) -> str:
    """Reset per-run state while forwarding the user's request."""
    ctx.state["review_count"] = 0
    ctx.state["feedback"] = ""
    ctx.state["current_draft"] = ""
    return node_input


writer = Agent(
    name="draft_writer",
    model=MODEL,
    instruction="Write a concise first draft that satisfies the user's request.",
    output_key="current_draft",
)

critic = Agent(
    name="draft_critic",
    model=MODEL,
    instruction="""Review the current draft from {current_draft}.
The number of completed earlier reviews is {review_count}.
Return specific, actionable feedback. Return only 'APPROVED' when the draft
needs no further changes.
""",
    output_key="feedback",
)

refiner = Agent(
    name="draft_refiner",
    model=MODEL,
    instruction="""Revise the complete draft in {current_draft} using {feedback}.
Return the complete revised document, not a description of your changes.
""",
    output_key="current_draft",
)


@node
def choose_next_step(ctx: Context) -> Event:
    """Route to another refinement or finish at the safety limit."""
    review_count = int(ctx.state.get("review_count", 0)) + 1
    feedback = str(ctx.state.get("feedback", ""))
    ctx.state["review_count"] = review_count

    approved = feedback.strip().upper().startswith("APPROVED")
    finished = (approved and review_count >= MIN_REVIEWS) or (
        review_count >= MAX_REVIEWS
    )
    return Event(
        output={
            "review_count": review_count,
            "approved": approved,
            "reached_limit": review_count >= MAX_REVIEWS,
        },
        route="finish" if finished else "refine",
    )


@node
def return_final_document(ctx: Context) -> str:
    """Make the latest draft the workflow's terminal output."""
    return str(ctx.state.get("current_draft", "No draft was produced."))


# The routed edge from choose_next_step makes the cycle conditional, while the
# review counter keeps that cycle safely bounded.
root_agent = Workflow(
    name="document_refinement_workflow",
    description="Draft, critique, and refine a document up to five times.",
    edges=[
        (
            "START",
            initialize_refinement,
            writer,
            critic,
            choose_next_step,
        ),
        (
            choose_next_step,
            {"refine": refiner, "finish": return_final_document},
        ),
        (refiner, critic),
    ],
)

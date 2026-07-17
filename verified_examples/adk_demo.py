"""Shared deterministic Google ADK runtime helpers for the book examples."""

from __future__ import annotations

import json
import os
from typing import Any

from google.adk.agents import BaseAgent
from google.adk.events import Event
from google.adk.runners import InMemoryRunner
from google.genai import types


MODEL = os.environ.get("GOOGLE_ADK_MODEL", "gemini-flash-latest")


def trace(stage: str, message: str, **data: Any) -> None:
    """Emit a machine-readable line that the reader renders as an AI trace."""
    print(
        json.dumps(
            {"type": "trace", "stage": stage, "message": message, "data": data},
            sort_keys=True,
        ),
        flush=True,
    )


def require_api_key() -> str:
    """Require model credentials without ever exposing the secret value."""
    for name in ("GOOGLE_API_KEY", "GEMINI_API_KEY"):
        if os.environ.get(name):
            trace("auth", "Gemini API credential loaded by the service", variable=name)
            return name
    raise RuntimeError(
        "GOOGLE_API_KEY is required. Configure it on the Mia service; "
        "never put model credentials in browser code."
    )


def event_text(event: Event) -> str:
    if event.output is not None:
        return str(event.output)
    if not event.content or not event.content.parts:
        return ""
    return "".join(part.text or "" for part in event.content.parts if part.text)


async def execute(
    root_agent: Any,
    prompt: str,
    *,
    app_name: str,
) -> dict[str, Any]:
    """Run an ADK graph through its real runner and in-memory session service."""
    require_api_key()
    runner = (
        InMemoryRunner(agent=root_agent, app_name=app_name)
        if isinstance(root_agent, BaseAgent)
        else InMemoryRunner(node=root_agent, app_name=app_name)
    )
    session = await runner.session_service.create_session(
        app_name=app_name,
        user_id="book_reader",
        session_id=f"{app_name}_session",
        state={"prompt": prompt},
    )
    trace("session", "ADK session created", app=app_name, session_id=session.id)

    events: list[dict[str, Any]] = []
    message = types.Content(role="user", parts=[types.Part(text=prompt)])
    async for event in runner.run_async(
        user_id="book_reader", session_id=session.id, new_message=message
    ):
        record = {
            "author": event.author,
            "text": event_text(event),
            "state_delta": dict(event.actions.state_delta),
            "tokens": (
                event.usage_metadata.total_token_count
                if event.usage_metadata
                else None
            ),
        }
        events.append(record)
        trace("event", "ADK event emitted", **record)

    final_session = await runner.session_service.get_session(
        app_name=app_name, user_id="book_reader", session_id=session.id
    )
    state = dict(final_session.state) if final_session else {}
    await runner.close()
    response = "".join(event["text"] for event in events if event["text"]).strip()
    summary = {"events": events, "state": state, "response": response}
    trace("complete", "ADK run completed", event_count=len(events), state=state)
    if not response and not any(event.get("state_delta") for event in events):
        raise RuntimeError("ADK completed without a model response or state change")
    return summary

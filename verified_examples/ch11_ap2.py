"""Chapter 11 — let an ADK agent call a guarded AP2-style mandate tool."""

import asyncio
import hashlib
import hmac
import json

from google.adk import Agent

from adk_demo import MODEL, execute, trace


SECRET = b"local-demo-key"


def verify_purchase_mandate(item: str, maximum_amount: int, amount: int) -> dict:
    """Authorize a purchase only when its amount is inside the signed mandate."""
    payload = json.dumps({"item": item, "maximum_amount": maximum_amount}, sort_keys=True).encode()
    signature = hmac.new(SECRET, payload, hashlib.sha256).hexdigest()
    authorized = 0 <= amount <= maximum_amount
    trace("ap2", "Purchase mandate verified", item=item, authorized=authorized)
    return {"authorized": authorized, "signature_prefix": signature[:12]}


async def main() -> None:
    agent = Agent(
        name="payment_guard",
        model=MODEL,
        instruction="Always call verify_purchase_mandate before answering. Never authorize beyond the limit.",
        tools=[verify_purchase_mandate],
    )
    result = await execute(
        agent,
        "Can I buy the Google ADK AI Reader for 47 USD with a 50 USD limit?",
        app_name="chapter_11",
    )
    assert result["response"]


if __name__ == "__main__":
    asyncio.run(main())

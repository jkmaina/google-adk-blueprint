"""End-to-end contract: every chapter example executes and emits ADK traces."""

from __future__ import annotations

import asyncio
from importlib.metadata import version
import json
import subprocess
import sys
from pathlib import Path

from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from mcp import StdioServerParameters
import pytest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = sorted(ROOT.glob("ch*.py"))


def test_google_adk_version() -> None:
    assert version("google-adk") == "2.6.3"


def test_mcp_server_advertises_search_books() -> None:
    async def check_server() -> None:
        toolset = McpToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command=sys.executable,
                    args=[str(ROOT / "example_mcp_server.py")],
                ),
                timeout=5.0,
            ),
            tool_filter=["search_books"],
        )
        try:
            tools = await toolset.get_tools()
            assert [tool.name for tool in tools] == ["search_books"]
        finally:
            await toolset.close()

    asyncio.run(check_server())


@pytest.mark.parametrize("example", EXAMPLES, ids=lambda path: path.stem)
def test_chapter_example(example: Path) -> None:
    completed = subprocess.run(
        [sys.executable, str(example)],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=60,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    records = [
        json.loads(line)
        for line in completed.stdout.splitlines()
        if line.lstrip().startswith("{")
    ]
    assert records, f"{example.name} emitted no trace records"
    assert all(record["type"] == "trace" for record in records)
    assert any(record["stage"] == "event" for record in records)
    assert any(record["stage"] == "complete" for record in records)


def test_exactly_one_example_per_manuscript_chapter() -> None:
    assert len(EXAMPLES) == 12

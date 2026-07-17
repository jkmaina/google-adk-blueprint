"""End-to-end contract: every chapter example executes and emits ADK traces."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = sorted(ROOT.glob("ch*.py"))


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

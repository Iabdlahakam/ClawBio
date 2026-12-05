"""Test configuration: point the skill at a saved indices.json so tests never run insulin-index-review."""

from pathlib import Path

import pytest

FIXTURES = Path(__file__).resolve().parent / "fixtures"


@pytest.fixture(autouse=True)
def _saved_indices(monkeypatch):
    """insulin-index-review's real demo output (saved 2026-12-05), used wherever no indices file is given."""
    monkeypatch.setenv("IEM_INDICES_JSON", str(FIXTURES / "indices_iir_demo.json"))

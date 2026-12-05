"""Test configuration: point the skill at a saved indices.json so tests never run insulin-index-review."""

from pathlib import Path

import pytest

FIXTURES = Path(__file__).resolve().parent / "fixtures"


@pytest.fixture(autouse=True)
def _saved_indices(monkeypatch):
    """insulin-index-review's real demo output (saved 2026-12-05), used wherever no indices file is given."""
    monkeypatch.setenv("IEM_INDICES_JSON", str(FIXTURES / "indices_iir_demo.json"))


@pytest.fixture(autouse=True)
def _no_repository_network(monkeypatch):
    """Repository, Europe PMC and file downloads fail fast and offline, so no test depends on the network.

    Patched on the objects the script itself uses (insulin_evidence_mapper.iem_repos / .iem_download): test
    modules re-register sibling modules in sys.modules, so patching by name could miss them.
    Tests that exercise a client replace _get/_post themselves."""
    import sys
    import requests

    def blocked(*a, **k):
        raise requests.exceptions.ConnectionError("network disabled in tests")

    main = sys.modules.get("insulin_evidence_mapper")
    if main is None:
        return
    monkeypatch.setattr(main.iem_repos.RepoClient, "_get", blocked)
    monkeypatch.setattr(main.iem_repos.RepoClient, "_post", blocked)
    monkeypatch.setattr(main.iem_download, "http_fetch", blocked)

"""--include-mendeley: assess one named Mendeley dataset (here SUGAR, 10.17632/9z7ncwvxnz) alongside the search.

The live client is replaced by a stub that serves the saved real responses (tests/fixtures/real, captured 2026-12-05);
file fetches serve only the one saved real file (main_data_for_mendeley.csv, CC BY 4.0) and refuse every other URL.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

SKILL_DIR = Path(__file__).resolve().parent.parent
REPO = SKILL_DIR.parent.parent
sys.path.insert(0, str(SKILL_DIR))
sys.path.insert(0, str(REPO))

import insulin_evidence_mapper as M  # noqa: E402

REAL = Path(__file__).parent / "fixtures" / "real"
MAIN_URL = "https://data.mendeley.com/public-files/datasets/9z7ncwvxnz/files/f67a2350-2585-4eae-9c08-2b202633c696/file_downloaded"
SUGAR = json.loads((REAL / "mendeley_dataset_9z7ncwvxnz_real.json").read_text(encoding="utf-8"))


class StubClient:
    searched = []

    def search(self, question, repositories, per_repo):
        StubClient.searched.append(tuple(repositories))
        return {"records": [], "warnings": [], "repositories_searched": [], "repositories_failed": []}

    def supplements(self, papers, limit):
        return {"records": [], "warnings": []}

    def mendeley_dataset(self, ref):
        ident = M.iem_repos.mendeley_id(ref)
        if ident != "9z7ncwvxnz":
            raise ValueError("Mendeley Data answered with a page that is not JSON")
        return M.iem_repos.parse_mendeley_dataset(SUGAR)


def fetch(url, max_bytes):
    if url == MAIN_URL:
        return (REAL / "mendeley_9z7ncwvxnz_main_data_for_mendeley.csv").read_bytes()
    raise ValueError("not available in this test")


def collect(monkeypatch, refs, repositories=()):
    monkeypatch.setattr(M.iem_repos, "RepoClient", StubClient)
    indices, _ = M.iem_indices.default_indices()
    args = SimpleNamespace(demo=False, repositories=list(repositories), supplements=False, include_mendeley=refs,
                           min_participants=3, max_papers=5, max_repo_records=5)
    return M.collect_other_sources(args, {"papers": [], "datasets": {}}, "euglycemic clamp",
                                   ["spise-vs-clamp", "homa-ir-vs-clamp"], indices, fetch)


def test_named_dataset_is_assessed_per_analysis_and_cannot_support_either(monkeypatch):
    out = collect(monkeypatch, ["10.17632/9z7ncwvxnz"])
    (rec,) = out["inspected"]
    assert rec["accession"] == "mendeley:9z7ncwvxnz" and rec["license"]["open"] is True
    assert rec["downloadable"] is True
    main = next(f for f in rec["files"] if f["name"] == "main_data_for_mendeley.csv")
    assert main["opened"] is True and main["tables"][0]["n_rows"] == 95
    assert rec["individual_level"] == "no"  # demographics only: nothing the skill reads is measured per participant
    for a in ("spise-vs-clamp", "homa-ir-vs-clamp"):
        res = rec["by_analysis"][a]
        assert res["status"] == "no_mapped_columns" and res["complete_participants"] == 0
        assert "clamp_outcome" in res["missing_columns"]
    unopened = [f for f in rec["files"] if not f["opened"]]
    assert unopened and all(f["note"].startswith("not opened") for f in unopened)  # nothing silently skipped


def test_reference_found_by_both_search_and_flag_is_listed_once(monkeypatch):
    class Both(StubClient):
        def search(self, question, repositories, per_repo):
            return {"records": [M.iem_repos.parse_mendeley_dataset(SUGAR)], "warnings": [],
                    "repositories_searched": ["Mendeley Data"], "repositories_failed": []}

    monkeypatch.setattr(M.iem_repos, "RepoClient", Both)
    indices, _ = M.iem_indices.default_indices()
    args = SimpleNamespace(demo=False, repositories=["mendeley"], supplements=False, include_mendeley=["9z7ncwvxnz"],
                           min_participants=3, max_papers=5, max_repo_records=5)
    out = M.collect_other_sources(args, {"papers": [], "datasets": {}}, "q", ["spise-vs-clamp"], indices, fetch)
    assert [r["accession"] for r in out["records"]] == ["mendeley:9z7ncwvxnz"]


def test_unreachable_named_dataset_is_a_warning_and_nothing_is_invented(monkeypatch):
    out = collect(monkeypatch, ["10.17632/abcdefghij"])
    assert out["records"] == [] and out["inspected"] == []
    assert any("abcdefghij" in w and "not assessed" in w for w in out["warnings"])


def test_flag_is_off_by_default(monkeypatch):
    out = collect(monkeypatch, None)
    assert out["records"] == []


def test_bad_reference_is_rejected_before_any_work(tmp_path):
    with pytest.raises(SystemExit):
        M.main(["--demo", "--output", str(tmp_path / "o"), "--include-mendeley", "https://evil.example/datasets/9z7ncwvxnz"])
    assert not (tmp_path / "o").exists()


def test_offline_demo_reports_that_it_cannot_look_up_a_named_dataset(tmp_path):
    out = tmp_path / "o"
    M.main(["--demo", "--output", str(out), "--include-mendeley", "10.17632/9z7ncwvxnz"])
    res = json.loads((out / "result.json").read_text())
    warns = res["data"]["warnings"]
    assert any("9z7ncwvxnz" in w and "not assessed" in w for w in warns)
    assert "9z7ncwvxnz" in (out / "reproducibility" / "commands.sh").read_text()  # the replay command keeps the flag


def test_flag_is_allowed_through_clawbio_run():
    from clawbio import cli
    spec = cli.SKILLS["insulin-evidence"]
    assert "--include-mendeley" in spec["allowed_extra_flags"]

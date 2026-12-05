"""End-to-end tests for the CLI, report and output contract (offline: synthetic demo)."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parent.parent
REPO = SKILL_DIR.parent.parent
sys.path.insert(0, str(SKILL_DIR))
sys.path.insert(0, str(REPO))

import insulin_evidence_mapper as M  # noqa: E402

SCRIPT = SKILL_DIR / "insulin_evidence_mapper.py"
OUT_FILES = ["report.md", "result.json", "tables/evidence_table.csv", "tables/verdict_checks.csv",
             "reproducibility/commands.sh", "reproducibility/environment.yml",
             "reproducibility/checksums.sha256"]


@pytest.fixture(scope="module")
def demo_dir(tmp_path_factory):
    out = tmp_path_factory.mktemp("iem_demo")
    M.main(["--demo", "--output", str(out)])
    return out


class TestOutputContract:
    def test_every_documented_file_is_written(self, demo_dir):
        for rel in OUT_FILES:
            assert (demo_dir / rel).is_file(), rel

    def test_skill_md_lists_what_is_written(self):
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        for rel in OUT_FILES:
            assert rel.split("/")[-1] in text, rel


def test_demo_covers_all_three_verdicts_by_construction(demo_dir):
    res = json.loads((demo_dir / "result.json").read_text())
    verdicts = {r["accession"]: r["verdict"] for r in res["data"]["rows"]}
    assert set(verdicts.values()) == {"READY_TO_ANALYZE", "MISSING_INFORMATION", "DIFFERENT_QUESTION"}
    assert res["summary"]["n_rows"] == len(verdicts)


def test_every_verdict_row_links_a_source_and_gives_a_reason(demo_dir):
    res = json.loads((demo_dir / "result.json").read_text())
    for row in res["data"]["rows"]:
        assert row["reasons"] and row["source_links"]
        for c in row["checks"]:
            assert c["detail"] and c["source_url"]


def test_evidence_table_csv_has_the_requested_columns(demo_dir):
    with (demo_dir / "tables/evidence_table.csv").open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    need = {"pmid", "paper_url", "dataset", "dataset_url", "organism", "insulin_sensitivity_measure",
            "named_clamp_outcome", "n_samples", "n_participants", "variables_available", "units",
            "sampling_conditions", "complete_participants", "analysis", "verdict", "reasons", "source_links"}
    assert need <= set(rows[0])
    assert all(r["verdict"] and r["reasons"] and r["source_links"] for r in rows)


def test_report_states_scope_and_never_claims_novelty(demo_dir):
    text = (demo_dir / "report.md").read_text(encoding="utf-8")
    assert "do not establish novelty" in text.lower()
    low = text.lower()
    # "novel" may only appear inside the sentence that disclaims novelty.
    assert low.count("novel") == low.count("novelty") >= 1
    assert not re.search(r"first study|no prior (study|work)|research gap (exists|confirmed)", low)
    assert "ClawBio is a research and educational tool" in text
    assert "synthetic" in text.lower()  # demo output is labelled


def test_outputs_contain_no_absolute_paths(demo_dir):
    for rel in OUT_FILES:
        if rel == "reproducibility/commands.sh":
            continue
        assert str(demo_dir) not in (demo_dir / rel).read_text(encoding="utf-8"), rel
        assert "/Users/" not in (demo_dir / rel).read_text(encoding="utf-8"), rel


def test_checksums_cover_outputs_and_verify(demo_dir):
    lines = (demo_dir / "reproducibility/checksums.sha256").read_text().splitlines()
    labels = {l.split("  ", 1)[1] for l in lines}
    assert {"report.md", "result.json", "tables/evidence_table.csv"} <= labels
    for l in lines:
        digest, label = l.split("  ", 1)
        assert hashlib.sha256((demo_dir / label).read_bytes()).hexdigest() == digest


def test_cli_demo_runs_as_a_subprocess_and_writes_only_under_output(tmp_path):
    before = {p for p in SKILL_DIR.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    r = subprocess.run([sys.executable, str(SCRIPT), "--demo", "--output", str(tmp_path / "o")],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    after = {p for p in SKILL_DIR.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    assert before == after


def test_query_required_without_demo(tmp_path):
    with pytest.raises(SystemExit):
        M.main(["--output", str(tmp_path)])


def test_min_participants_must_be_at_least_three(tmp_path):
    with pytest.raises(SystemExit):
        M.main(["--demo", "--output", str(tmp_path), "--min-participants", "2"])


def test_unknown_analysis_rejected(tmp_path):
    with pytest.raises(SystemExit):
        M.main(["--demo", "--output", str(tmp_path), "--analysis", "bogus"])


def test_curation_file_without_source_is_rejected(tmp_path):
    cur = tmp_path / "cur.json"
    cur.write_text(json.dumps({"GSE_SYNTH_B": {"fasting_documented": {"quote": "fasted"}}}))
    with pytest.raises(SystemExit):
        M.main(["--demo", "--output", str(tmp_path / "o"), "--curation", str(cur)])


def test_live_run_with_mocked_source_end_to_end(tmp_path, monkeypatch):
    """The live path (LiveSource) is exercised with the real saved responses, no network."""
    import iem_sources as S
    real = SKILL_DIR / "tests" / "fixtures" / "real"
    soft = {a: S.parse_soft((real / f"{a}_excerpt.soft").read_text(encoding="utf-8"))
            for a in ("GSE13070", "GSE157988", "GSE161721")}
    papers = S.parse_pubmed_xml((real / "efetch_real.xml").read_text(encoding="utf-8"))
    gds = S.parse_gds_esummary(json.loads((real / "gds_esummary_real.json").read_text()))
    links = S.parse_elink(json.loads((real / "elink_real.json").read_text()))
    uid_by_acc = {"GSE13070": "200013070", "GSE157988": "200157988", "GSE161721": "200161721",
                  "GSE159527": "200159527"}

    class Fake(S.LiveSource):
        def search_pubmed(self, query, retmax):
            return [p["pmid"] for p in papers], len(papers)

        def fetch_papers(self, pmids):
            return [p for p in papers if p["pmid"] in pmids]

        def link_gds(self, pmids):
            return {k: v for k, v in links.items() if k in pmids}

        def gds_records(self, uids):
            return {a: dict(r, uid=uid_by_acc.get(a)) for a, r in gds.items() if uid_by_acc.get(a) in uids}

        def fetch_soft(self, acc):
            return soft.get(acc)

    monkeypatch.setattr(M.iem_sources, "LiveSource", Fake)
    M.main(["--query", "insulin resistance clamp", "--output", str(tmp_path)])
    res = json.loads((tmp_path / "result.json").read_text())
    by = {r["accession"]: r["verdict"] for r in res["data"]["rows"]}
    assert by["GSE13070"] == "MISSING_INFORMATION"
    assert by["GSE161721"] == "DIFFERENT_QUESTION"
    assert by["GSE159527"] == "DIFFERENT_QUESTION"
    assert res["data"]["search"]["query"] == "insulin resistance clamp"
    assert res["data"]["search"]["pubmed_total_matches"] == 4

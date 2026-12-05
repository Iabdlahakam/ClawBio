"""End-to-end tests for the insulin-index-review CLI, report and output contract.

The demo and the live-mode tests are offline: the demo reads the PubMed / PMC records saved in
examples/fixtures (retrieved 2026-12-05), and the live-mode test swaps the network client for a stub.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parent.parent
REPO = SKILL_DIR.parent.parent
sys.path.insert(0, str(SKILL_DIR))
sys.path.insert(0, str(REPO))

import insulin_index_review as M  # noqa: E402

FIXTURES = SKILL_DIR / "examples" / "fixtures"
OUT_FILES = ["report.md", "evidence_table.csv", "indices.json", "result.json",
             "reproducibility/commands.sh", "reproducibility/environment.yml", "reproducibility/checksums.sha256"]
DISCLAIMER = ("ClawBio is a research and educational tool. It is not a medical device and does not provide "
              "clinical diagnoses. Consult a healthcare professional before making any medical decisions.")


@pytest.fixture(scope="module")
def demo_dir(tmp_path_factory):
    out = tmp_path_factory.mktemp("iir_demo")
    M.main(["--demo", "--output", str(out)])
    return out


def _rows(d):
    with (d / "evidence_table.csv").open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


class TestOutputContract:
    def test_every_documented_file_is_written(self, demo_dir):
        for rel in OUT_FILES:
            assert (demo_dir / rel).is_file(), rel

    def test_skill_md_lists_what_is_written(self):
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        for rel in OUT_FILES:
            assert rel.split("/")[-1] in text, rel
        assert "reproducibility/" in text

    def test_checksums_verify_from_inside_the_output_dir(self, demo_dir):
        for line in (demo_dir / "reproducibility" / "checksums.sha256").read_text().splitlines():
            digest, name = line.split(None, 1)
            assert hashlib.sha256((demo_dir / name.strip().lstrip("*")).read_bytes()).hexdigest() == digest

    def test_no_absolute_input_or_home_path_leaks_into_reports(self, demo_dir):
        for rel in ["report.md", "result.json", "indices.json", "evidence_table.csv"]:
            text = (demo_dir / rel).read_text(encoding="utf-8")
            assert str(SKILL_DIR) not in text and str(Path.home()) not in text, rel

    def test_nothing_is_written_outside_the_output_dir(self, demo_dir):
        before = {p for p in SKILL_DIR.rglob("*") if p.is_file() and "__pycache__" not in p.parts
                  and ".hypothesis" not in p.parts}
        assert not [p for p in before if p.name in {"report.md", "evidence_table.csv", "indices.json", "result.json"}]


class TestEvidenceTable:
    def test_columns(self, demo_dir):
        with (demo_dir / "evidence_table.csv").open(encoding="utf-8", newline="") as fh:
            header = next(csv.reader(fh))
        assert header == M.iir_build.CSV_COLUMNS
        for needed in ["index_id", "pmid", "field", "value", "units", "source_url", "quote", "scope",
                       "quote_verified", "extraction", "platform", "cost_tier"]:
            assert needed in header

    def test_every_value_has_a_link_and_a_verbatim_quote(self, demo_dir):
        n = 0
        for r in _rows(demo_dir):
            if r["value"] == "":
                continue
            n += 1
            assert r["source_url"].startswith("https://"), r
            assert r["quote"], r
            assert r["quote_verified"] == "True", r
        assert n > 100

    def test_abstract_only_rows_are_marked(self, demo_dir):
        rows = _rows(demo_dir)
        assert {r["scope"] for r in rows} == {"abstract_only", "pmc_fulltext"}
        spise = next(r for r in rows if r["index_id"] == "spise" and r["field"] == "formula")
        assert spise["scope"] == "abstract_only" and spise["pmid"] == "27471037"

    def test_formula_rows_for_the_four_required_known_answer_indices(self, demo_dir):
        by = {r["index_id"]: r for r in _rows(demo_dir) if r["field"] == "formula"}
        for k in ("homa_ir", "quicki", "matsuda_isi", "spise"):
            assert by[k]["value"] and by[k]["quote"]

    def test_gutt_stumvoll_ogis_have_no_formula_value(self, demo_dir):
        for k in ("gutt", "stumvoll", "ogis"):
            r = next(r for r in _rows(demo_dir) if r["index_id"] == k and r["field"] == "formula")
            assert r["value"] == "" and "not_stated_in_source" in r["notes"]


class TestIndicesJson:
    def test_structure(self, demo_dir):
        doc = json.loads((demo_dir / "indices.json").read_text())
        assert doc["schema"] == "insulin-index-review/indices/1"
        assert {i["id"] for i in doc["indices"]} >= {"homa_ir", "quicki", "matsuda_isi", "spise", "tyg", "tyg_bmi",
                                                      "mets_ir", "tg_hdl_ratio", "stumvoll", "gutt", "ogis", "avignon"}
        assert doc["omics_markers"]
        assert doc["disclaimer"] == DISCLAIMER
        assert "NaN" not in (demo_dir / "indices.json").read_text()

    def test_expressions_evaluate_to_known_answers(self, demo_dir):
        doc = json.loads((demo_dir / "indices.json").read_text())
        idx = {i["id"]: i for i in doc["indices"]}
        f = M.iir_formulas
        assert f.safe_eval(idx["spise"]["formula"]["expression"], {"HDL_C": 50, "TG": 100, "BMI": 25}) == pytest.approx(6.637690059442601)
        assert f.safe_eval(idx["quicki"]["formula"]["expression"], {"I0": 10, "G0": 100}) == pytest.approx(1 / 3)

    def test_variables_carry_unit_tier_and_rationale(self, demo_dir):
        doc = json.loads((demo_dir / "indices.json").read_text())
        spise = next(i for i in doc["indices"] if i["id"] == "spise")
        for v in spise["variables"]:
            assert {"symbol", "name", "unit", "cost_tier", "rationale"} <= set(v)
        assert next(v for v in spise["variables"] if v["symbol"] == "TG")["unit"]["value"] == "mg/dL"


class TestReport:
    def test_report_has_disclaimer_and_honesty_sections(self, demo_dir):
        text = (demo_dir / "report.md").read_text(encoding="utf-8")
        assert DISCLAIMER in text
        assert "## Formulas" in text and "## Validation against the clamp" in text and "## Omics markers" in text
        assert "abstract only" in text.lower()
        assert "not validated against the clamp" in text.lower()  # TyG-BMI / Avignon / TG-HDL are flagged
        assert "cost tier" in text.lower() and "ClawBio classification" in text

    def test_report_states_what_could_not_be_extracted(self, demo_dir):
        text = (demo_dir / "report.md").read_text(encoding="utf-8")
        for name in ("Gutt", "Stumvoll", "OGIS"):
            assert re.search(rf"{name}.*formula not extracted", text, re.I | re.S), name

    def test_every_link_in_the_report_points_at_pubmed_or_pmc(self, demo_dir):
        text = (demo_dir / "report.md").read_text(encoding="utf-8")
        urls = set(re.findall(r"\]\((https?://[^)\s]+)\)", text))
        assert urls
        for u in urls:
            assert u.startswith(("https://pubmed.ncbi.nlm.nih.gov/", "https://pmc.ncbi.nlm.nih.gov/")), u


class TestResultJson:
    def test_envelope(self, demo_dir):
        res = json.loads((demo_dir / "result.json").read_text())
        assert res["skill"] == "insulin-index-review"
        s = res["summary"]
        assert s["n_indices"] >= 12 and s["n_omics"] >= 5 and s["demo"] is True
        assert s["unverified_quotes"] == 0


class TestCli:
    def test_overwrite_warning(self, demo_dir, capsys):
        M.main(["--demo", "--output", str(demo_dir)])
        assert "will be overwritten" in capsys.readouterr().err

    def test_bad_curation_file_is_rejected(self, tmp_path):
        bad = tmp_path / "c.json"
        bad.write_text(json.dumps({"indices": [{"id": "x", "formula": {"text": {"value": "a=b", "source": "pubmed:1"}}}]}))
        with pytest.raises(SystemExit) as e:
            M.main(["--demo", "--output", str(tmp_path / "o"), "--curation", str(bad)])
        assert e.value.code == 2

    def test_max_papers_must_be_positive(self, tmp_path):
        with pytest.raises(SystemExit):
            M.main(["--demo", "--output", str(tmp_path / "o"), "--max-papers", "0"])


class _StubLive:
    """Stands in for LiveSource: serves the saved records plus one uncurated paper, no network."""

    name = "stub"

    def __init__(self):
        fx = M.iir_sources.FixtureSource(FIXTURES)
        self._fx = fx
        self.extra = {
            "99999991": {
                "pmid": "99999991", "title": "A hypothetical validation study", "doi": None, "pmcid": None,
                "journal": "J Test", "year": "2024", "url": "https://pubmed.ncbi.nlm.nih.gov/99999991/",
                "abstract_sections": [(None, "We compared the new index with the euglycemic clamp in 40 adults. "
                                               "It correlated with the M value (r = 0.55). Closing remark.")],
                "abstract": "We compared the new index with the euglycemic clamp in 40 adults. "
                            "It correlated with the M value (r = 0.55). Closing remark.",
            }
        }
        self.searched = []

    def search_pmids(self, query, max_papers):
        self.searched.append(query)
        return self._fx.search_pmids(100) + ["99999991"]

    def fetch_records(self, pmids):
        out = {}
        for p in pmids:
            out[p] = self.extra.get(p) or self._fx.record(p)
        return out

    def pmc_text(self, pmcid):
        return self._fx.pmc_text(pmcid)


def test_live_mode_keeps_curated_rows_verified_and_marks_new_papers_as_unreviewed_candidates(tmp_path, monkeypatch):
    stub = _StubLive()
    monkeypatch.setattr(M.iir_sources, "LiveSource", lambda: stub)
    M.main(["--query", "QUICKI", "--output", str(tmp_path)])
    rows = _rows(tmp_path)
    cand = [r for r in rows if r["pmid"] == "99999991"]
    assert cand and all(r["extraction"] == "auto_candidate_unreviewed" for r in cand)
    assert all(r["scope"] == "abstract_only" and r["quote_verified"] == "True" for r in cand)
    assert all(r["index_id"] == "" for r in cand)  # no index is guessed for an unknown paper
    assert any("QUICKI" in q for q in stub.searched)
    curated_rows = [r for r in rows if r["extraction"] == "curated"]
    assert curated_rows and all(r["quote_verified"] == "True" for r in curated_rows)
    doc = json.loads((tmp_path / "indices.json").read_text())
    assert next(i for i in doc["indices"] if i["id"] == "spise")["formula"]["status"] == "extracted"


def test_live_mode_fetch_failure_stops_without_fabricating(tmp_path, monkeypatch, capsys):
    class Boom(_StubLive):
        def search_pmids(self, query, max_papers):
            raise RuntimeError("PubMed unreachable")

    monkeypatch.setattr(M.iir_sources, "LiveSource", lambda: Boom())
    with pytest.raises(SystemExit) as e:
        M.main(["--query", "QUICKI", "--output", str(tmp_path)])
    assert e.value.code == 1
    assert "PubMed unreachable" in capsys.readouterr().err
    assert not (tmp_path / "indices.json").exists()


def test_live_mode_drift_in_a_saved_quote_is_surfaced(tmp_path, monkeypatch):
    """If PubMed changes an abstract so a curated quote no longer matches, the row turns unverified."""
    stub = _StubLive()
    real = stub._fx.record("27471037")
    drifted = dict(real, abstract=real["abstract"].replace("600 ×", "700 ×"))
    orig_fetch = stub.fetch_records
    stub.fetch_records = lambda pm: {**orig_fetch(pm), "27471037": drifted}
    monkeypatch.setattr(M.iir_sources, "LiveSource", lambda: stub)
    M.main(["--query", "SPISE", "--output", str(tmp_path)])
    res = json.loads((tmp_path / "result.json").read_text())
    assert res["summary"]["unverified_quotes"] >= 1
    doc = json.loads((tmp_path / "indices.json").read_text())
    spise = next(i for i in doc["indices"] if i["id"] == "spise")
    assert spise["formula"]["status"] == "unverified" and spise["formula"]["expression"] is None


def test_live_mode_reports_why_a_source_could_not_be_fetched(tmp_path, monkeypatch):
    """A fetch failure must show up as a warning naming the source, not only as unverified quotes."""
    stub = _StubLive()
    stub.errors = ["PMC4773118: 503 error after 3 attempts"]
    real_pmc = stub.pmc_text
    stub.pmc_text = lambda pmcid: None if pmcid == "PMC4773118" else real_pmc(pmcid)
    monkeypatch.setattr(M.iir_sources, "LiveSource", lambda: stub)
    M.main(["--query", "HOMA", "--output", str(tmp_path)])
    res = json.loads((tmp_path / "result.json").read_text())
    assert any("PMC4773118: 503 error after 3 attempts" in w for w in res["data"]["warnings"])
    assert res["summary"]["unverified_quotes"] >= 1
    doc = json.loads((tmp_path / "indices.json").read_text())
    homa = next(i for i in doc["indices"] if i["id"] == "homa_ir")
    assert homa["formula"]["status"] == "unverified" and homa["formula"]["expression"] is None

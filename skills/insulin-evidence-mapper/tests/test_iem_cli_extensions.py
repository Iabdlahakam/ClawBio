"""End-to-end tests for the repository search, supplementary tables, omics flags, indices.json and downloads."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parent.parent
REPO = SKILL_DIR.parent.parent
sys.path.insert(0, str(SKILL_DIR))
sys.path.insert(0, str(REPO))

import insulin_evidence_mapper as M  # noqa: E402

FIX = Path(__file__).parent / "fixtures"


def run(tmp_path, *extra, name="o"):
    out = tmp_path / name
    M.main(["--demo", "--output", str(out), *extra])
    return out, json.loads((out / "result.json").read_text())


# --------------------------------------------------------------------------- FSIVGTT secondary reference
def test_fsivgtt_analysis_labels_every_row_not_clamp_and_only_the_fsivgtt_dataset_is_ready(tmp_path):
    out, res = run(tmp_path, "--analysis", "spise-vs-fsivgtt")
    rows = {r["accession"]: r for r in res["data"]["rows"]}
    assert rows["GSE_SYNTH_F"]["verdict"] == "READY_TO_ANALYZE"
    assert all(r["verdict"] == "DIFFERENT_QUESTION" for a, r in rows.items() if a != "GSE_SYNTH_F")
    assert all(r["reference"] == "fsivgtt" and "not a clamp" in r["reference_label"].lower() for r in rows.values())
    text = (out / "report.md").read_text(encoding="utf-8")
    assert "FSIVGTT reference, not a clamp" in text and "secondary reference: results are not clamp results" in text


def test_both_references_can_be_requested_together(tmp_path):
    _, res = run(tmp_path, "--analysis", "spise-vs-clamp", "--analysis", "spise-vs-fsivgtt")
    assert {r["analysis"] for r in res["data"]["rows"]} == {"spise-vs-clamp", "spise-vs-fsivgtt"}
    f = {r["analysis"]: r["verdict"] for r in res["data"]["rows"] if r["accession"] == "GSE_SYNTH_F"}
    assert f == {"spise-vs-clamp": "DIFFERENT_QUESTION", "spise-vs-fsivgtt": "READY_TO_ANALYZE"}


# --------------------------------------------------------------------------- indices.json
def test_other_index_asks_for_its_own_variables(tmp_path):
    _, res = run(tmp_path, "--analysis", "homa-ir-vs-clamp")
    plan = res["data"]["analysis_plan"][0]
    assert plan["required"] == ["fasting_glucose", "fasting_insulin", "clamp_outcome"]
    assert all(r["verdict"] != "READY_TO_ANALYZE" for r in res["data"]["rows"])  # demo GEO data carry no insulin or glucose


def test_indices_file_flag_changes_the_requirements(tmp_path):
    doc = json.loads((FIX / "indices_iir_demo.json").read_text(encoding="utf-8"))
    for e in doc["indices"]:
        if e["id"] == "spise":
            e["variables"] = [v for v in e["variables"] if v["symbol"] != "HDL_C"]
    p = tmp_path / "my_indices.json"
    p.write_text(json.dumps(doc), encoding="utf-8")
    out, res = run(tmp_path, "--indices", str(p))
    assert res["data"]["analysis_plan"][0]["required"] == ["bmi", "triglycerides", "clamp_outcome"]
    assert "my_indices.json" in res["data"]["indices_source"]["source"]
    assert str(tmp_path) not in (out / "report.md").read_text(encoding="utf-8")


def test_default_indices_come_from_insulin_index_review_when_no_file_is_given(tmp_path, monkeypatch):
    monkeypatch.delenv("IEM_INDICES_JSON")
    _, res = run(tmp_path)
    src = res["data"]["indices_source"]
    assert src["generated_by"].startswith("insulin-index-review") and "generated offline" in src["source"]


@pytest.mark.parametrize("args", [["--analysis", "clamp-outcome-vs-expression"], ["--analysis", "nope-vs-clamp"],
                                  ["--repositories", "bogus"], ["--indices", "does_not_exist.json"],
                                  ["--max-repo-records", "0"]])
def test_bad_arguments_are_rejected(tmp_path, args):
    with pytest.raises(SystemExit):
        M.main(["--demo", "--output", str(tmp_path / "o"), *args])


def test_malformed_indices_file_is_rejected(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text('{"indices": []}')
    with pytest.raises(SystemExit):
        M.main(["--demo", "--output", str(tmp_path / "o"), "--indices", str(p)])


# --------------------------------------------------------------------------- repositories, supplements, omics
def test_other_sources_are_assessed_without_changing_geo_verdicts(tmp_path):
    out, res = run(tmp_path)
    recs = {r["accession"]: r for r in res["data"]["other_sources"]["records"]}
    assert recs["zenodo:SYNTH-1"]["individual_level"] == "yes"
    assert recs["zenodo:SYNTH-1"]["by_analysis"]["spise-vs-clamp"]["status"] == "individual_complete"
    assert recs["doi:10.0000/SYNTH.dryad2"]["by_analysis"]["spise-vs-clamp"]["status"] == "summary_table"
    assert recs["supplement:PMCSYNTH1"]["individual_level"] == "unverified"
    for acc in ("figshare:SYNTH-3", "phsSYNTH.v1.p1", "biolincc:synth-study"):
        assert recs[acc]["individual_level"] == "not_opened" and not recs[acc]["downloadable"]
    verdicts = {r["accession"]: r["verdict"] for r in res["data"]["rows"]}
    assert verdicts["GSE_SYNTH_A"] == "READY_TO_ANALYZE"  # unchanged by the Zenodo table


def test_omics_flags_are_reported_with_platform_n_and_followup(tmp_path):
    out, res = run(tmp_path)
    o = {x["dataset"]: x for x in res["data"]["omics"]}
    assert o["GSE_SYNTH_F"]["platform"]["gpl"] == ["GPL_SYNTH_2"] and o["GSE_SYNTH_F"]["n_samples"] == 5
    assert o["GSE_SYNTH_F"]["incident_diabetes_followup"]["status"] == "documented"
    assert o["GSE_SYNTH_A"]["incident_diabetes_followup"]["status"] == "not_found"
    rows = list(csv.DictReader((out / "tables" / "omics_flags.csv").open(encoding="utf-8")))
    z = next(r for r in rows if r["accession"] == "zenodo:SYNTH-1")
    assert z["incident_diabetes_followup"] == "documented" and z["layers"] == "proteome"


def test_data_sources_csv_has_one_row_per_record_and_analysis(tmp_path):
    out, _ = run(tmp_path, "--analysis", "spise-vs-clamp", "--analysis", "spise-vs-fsivgtt")
    rows = list(csv.DictReader((out / "tables" / "data_sources.csv").open(encoding="utf-8")))
    z = [r for r in rows if r["accession"] == "zenodo:SYNTH-1"]
    assert {r["analysis"] for r in z} == {"spise-vs-clamp", "spise-vs-fsivgtt"}
    assert next(r for r in z if r["analysis"] == "spise-vs-fsivgtt")["missing_columns"] == "fsivgtt_si"


def test_repositories_none_and_selection(tmp_path):
    def repos(res):  # GEO's own supplementary files are always looked at; they are not a repository search
        return [r["repository"] for r in res["data"]["other_sources"]["records"] if r["repository"] != "GEO supplementary files"]
    _, none = run(tmp_path, "--repositories", "none", "--no-supplements", name="a")
    assert repos(none) == [] and none["data"]["other_sources"]["repositories_searched"] == []
    _, only = run(tmp_path, "--repositories", "dryad", "--no-supplements", name="b")
    assert repos(only) == ["Dryad"] and only["data"]["other_sources"]["supplements_checked"] == 0


def test_unreachable_repositories_are_reported_not_hidden_or_invented(tmp_path, monkeypatch):
    """conftest blocks the network; the live path must say so rather than return an empty-looking success."""
    import iem_sources as S

    class Empty(S.LiveSource):
        def search_pubmed(self, query, retmax):
            return [], 0

    monkeypatch.setattr(M.iem_sources, "LiveSource", Empty)
    M.main(["--query", "insulin resistance clamp", "--output", str(tmp_path)])
    res = json.loads((tmp_path / "result.json").read_text())
    other = res["data"]["other_sources"]
    assert set(other["repositories_failed"]) == {"Zenodo", "Figshare", "Dryad", "dbGaP", "BioLINCC", "Mendeley Data",
                                                       "NIDDK Central Repository"}
    assert other["records"] == [] and any("not searched" in w for w in res["data"]["warnings"])
    assert "not searched (failed)" in (tmp_path / "report.md").read_text(encoding="utf-8")


# --------------------------------------------------------------------------- downloads
def test_download_is_opt_in_and_keeps_only_open_individual_level_data(tmp_path):
    out, res = run(tmp_path)
    assert not (tmp_path / "data").exists() and res["data"]["downloads"] is None and res["summary"]["n_downloaded"] == 0
    dest = tmp_path / "data" / "public"
    out2, res2 = run(tmp_path, "--download-open", str(dest), name="o2")
    assert sorted(p.name for p in dest.iterdir() if p.is_dir()) == ["zenodo_SYNTH-1"]
    prov = json.loads((dest / "zenodo_SYNTH-1" / "provenance.json").read_text())
    assert prov["license"]["text"] == "cc-by-4.0" and prov["source_url"] == "https://example.invalid/synthetic/zenodo-1"
    assert prov["download_date"] and prov["files"][0]["sha256"] and prov["files"][0]["file_url"].startswith("fixture://")
    summary = (dest / "SUMMARY.md").read_text()
    assert "zenodo:SYNTH-1" in summary and "Nothing that needs an access application" in summary
    skipped = {s["accession"]: s["reason"] for s in res2["data"]["downloads"]["skipped"]}
    assert "licence is not open" in skipped["figshare:SYNTH-3"] and "controlled" in skipped["phsSYNTH.v1.p1"]
    assert "request" in skipped["biolincc:synth-study"] and "not individual-level" in skipped["doi:10.0000/SYNTH.dryad2"]
    text = (out2 / "report.md").read_text(encoding="utf-8")
    assert "## Downloaded datasets" in text and str(tmp_path) not in text
    assert res2["data"]["downloads"]["display_root"] == "public"  # outside the cwd: only the folder name, never an absolute path


def test_download_with_relative_dir_reports_a_relative_path(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    run(tmp_path, "--download-open", "data/public")
    text = (tmp_path / "o" / "report.md").read_text(encoding="utf-8")
    assert "Kept under `data/public`" in text and str(tmp_path) not in text
    assert (tmp_path / "data" / "public" / "SUMMARY.csv").exists()


def test_absolute_download_dir_inside_cwd_is_shown_relative(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _, res = run(tmp_path, "--download-open", str(tmp_path / "data" / "public"))
    assert res["data"]["downloads"]["display_root"] == "data/public"

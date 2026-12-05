"""Omics flags (platform, n) and whether incident-diabetes follow-up is documented.

Known answers from the saved real GEO records in tests/fixtures/real (captured 2026-12-05):
GSE13070 = GPL570 expression array, 364 samples; GSE157988 = GPL24676 RNA-seq, 92 samples; neither text says
anything about participants being followed for incident diabetes.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest
from hypothesis import given, settings, strategies as st

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR))
REAL = Path(__file__).parent / "fixtures" / "real"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SKILL_DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


S = _load("iem_sources")
O = _load("iem_omics")


def real_ds(acc, soft_file):
    gds = S.parse_gds_esummary(json.loads((REAL / "gds_esummary_real.json").read_text()))[acc]
    soft = S.parse_soft((REAL / soft_file).read_text(encoding="utf-8"))
    return {"accession": acc, "url": S.geo_url(acc), "soft_url": S.soft_url(acc), "gds": gds,
            "series": soft["series"], "samples": soft["samples"]}


PAPER = {"pmid": "1", "title": "t", "abstract": "", "url": "https://example.org/p/1"}


def ds_with(text, gdstype="Expression profiling by array", chars=()):
    sm = {"accession": "GSM1", "title": "s", "source_name": "m", "organism": "Homo sapiens",
          "characteristics": list(chars), "description": "", "protocols": [], "library_strategy": "", "series_ids": ["GSEX"],
          "platform_id": "GPL1"}
    return {"accession": "GSEX", "url": "https://example.org/g", "soft_url": None,
            "gds": {"taxon": "Homo sapiens", "gdstype": gdstype, "n_samples": 10, "gpl": "1", "title": "t", "pubmedids": []},
            "series": {"title": "t", "summary": [text], "overall_design": [], "types": [gdstype], "supplementary_files": [],
                       "platform_ids": ["GPL1"]}, "samples": [sm]}


# --------------------------------------------------------------------------- platform parsing (new fields)
def test_gds_esummary_exposes_platform_ids():
    recs = S.parse_gds_esummary(json.loads((REAL / "gds_esummary_real.json").read_text()))
    assert recs["GSE13070"]["gpl"] == "570" and recs["GSE161721"]["gpl"] == "7144;4133"


def test_soft_series_platform_ids():
    soft = S.parse_soft((REAL / "GSE13070_excerpt.soft").read_text(encoding="utf-8"))
    assert soft["series"]["platform_ids"] == ["GPL570"]
    assert soft["samples"][0]["platform_id"] == "GPL570"


# --------------------------------------------------------------------------- real datasets
def test_gse13070_is_an_array_dataset_with_364_samples_and_no_followup():
    f = O.omics_flags(PAPER, real_ds("GSE13070", "GSE13070_excerpt.soft"))
    assert f["omics_present"] is True and f["platform"]["gpl"] == ["GPL570"]
    assert f["platform"]["data_type"] == "Expression profiling by array" and f["n_samples"] == 364
    assert f["incident_diabetes_followup"]["status"] == "not_found"
    assert "not evidence that none exists" in f["incident_diabetes_followup"]["note"]


def test_gse157988_is_rnaseq_with_92_samples():
    f = O.omics_flags(PAPER, real_ds("GSE157988", "GSE157988_excerpt.soft"))
    assert f["platform"]["gpl"] == ["GPL24676"] and f["n_samples"] == 92
    assert "RNA-Seq" in f["platform"]["library_strategy"]
    assert f["layers"] == ["transcriptome"]


def test_participants_are_reported_only_when_known():
    f = O.omics_flags(PAPER, real_ds("GSE157988", "GSE157988_excerpt.soft"), n_participants=None)
    assert f["n_participants"] is None
    assert O.omics_flags(PAPER, real_ds("GSE157988", "GSE157988_excerpt.soft"), n_participants=40)["n_participants"] == 40


# --------------------------------------------------------------------------- follow-up detection
@pytest.mark.parametrize("text", [
    "Participants were followed for 5 years and 12 developed type 2 diabetes.",
    "Incident type 2 diabetes was ascertained at the 7-year visit.",
    "We compared converters to diabetes with non-converters.",
    "New-onset diabetes during follow-up was recorded.",
])
def test_strong_followup_statements_are_documented_with_a_quote(text):
    f = O.omics_flags(PAPER, ds_with(text))["incident_diabetes_followup"]
    assert f["status"] == "documented" and f["quote"] and f["source_url"]


@pytest.mark.parametrize("text", [
    "Patients with type 2 diabetes and healthy controls were profiled.",      # a diagnosis is not follow-up
    "A follow-up biopsy was taken after 6 weeks of metformin treatment.",     # follow-up without diabetes outcome
    "Insulin resistance was measured by clamp.",
    "",
])
def test_diagnosis_or_followup_alone_is_not_incident_diabetes(text):
    assert O.omics_flags(PAPER, ds_with(text))["incident_diabetes_followup"]["status"] == "not_found"


def test_weak_followup_near_diabetes_is_only_possible():
    f = O.omics_flags(PAPER, ds_with("Patients with diabetes were followed up for 6 weeks."))["incident_diabetes_followup"]
    assert f["status"] == "possible" and "confirm" in f["note"].lower()


def test_cross_sectional_design_is_stated_not_followup():
    f = O.omics_flags(PAPER, ds_with("A cross-sectional study of adults with and without type 2 diabetes."))
    assert f["incident_diabetes_followup"]["status"] == "cross_sectional_stated"


def test_strong_statement_wins_over_cross_sectional_wording():
    f = O.omics_flags(PAPER, ds_with("Cross-sectional baseline; 9 later developed type 2 diabetes."))
    assert f["incident_diabetes_followup"]["status"] == "documented"


def test_sample_field_naming_incident_diabetes_counts():
    f = O.omics_flags(PAPER, ds_with("", chars=[("incident t2d", "yes")]))["incident_diabetes_followup"]
    assert f["status"] == "documented" and "incident t2d" in f["quote"]


def test_abstract_is_used_only_for_single_dataset_papers():
    paper = dict(PAPER, abstract="Participants were followed and 10 developed type 2 diabetes.", n_linked_datasets=3)
    assert O.omics_flags(paper, ds_with(""))["incident_diabetes_followup"]["status"] == "possible_paper_only"
    single = dict(paper, n_linked_datasets=1)
    assert O.omics_flags(single, ds_with(""))["incident_diabetes_followup"]["status"] == "documented"


# --------------------------------------------------------------------------- non-omics and repository records
def test_non_omics_geo_type_is_flagged_absent():
    f = O.omics_flags(PAPER, ds_with("x", gdstype="Other"))
    assert f["omics_present"] is False and f["layers"] == []


def test_record_flags_use_metadata_keywords_and_never_invent_n():
    rec = {"repository": "Zenodo", "accession": "zenodo:1", "title": "Plasma proteomics and metabolomics in a prospective cohort",
           "description": "Participants were followed 8 years; incident type 2 diabetes recorded.", "url": "https://z/1", "files": []}
    f = O.record_flags(rec)
    assert set(f["layers"]) == {"proteome", "metabolome"} and f["n_participants"] is None
    assert f["incident_diabetes_followup"]["status"] == "documented"


def test_gap_record_flags_use_molecular_types_and_participants():
    rec = {"repository": "dbGaP", "accession": "phs1", "title": "x", "description": "", "url": "https://g/1", "files": [],
           "n_participants": 12771, "molecular_data_types": ["SNP Genotypes (Array)"]}
    f = O.record_flags(rec)
    assert f["layers"] == ["genotype"] and f["n_participants"] == 12771


# --------------------------------------------------------------------------- properties
@settings(deadline=None, max_examples=60)
@given(st.text(alphabet="abcdefghij klmnop,.;-0123456789", max_size=80))
def test_property_text_without_diabetes_never_documents_followup(text):
    assert O.omics_flags(PAPER, ds_with(text))["incident_diabetes_followup"]["status"] != "documented"

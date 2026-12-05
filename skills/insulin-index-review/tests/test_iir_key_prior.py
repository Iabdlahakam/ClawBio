"""Two key prior-work papers and their marking for novelty positioning.

1. Diabetologia 2023, doi 10.1007/s00125-023-05946-z (PMID 37329449): plasma proteomic signatures of the clamp M value in
   RISC and ULSAM. Already curated as `pea_m_value_signature_risc_ulsam`; this adds explicit protein-count rows and the mark.
2. Diabetologia 2018, doi 10.1007/s00125-018-4568-4 (PMID 29484470, Tura et al.): "Prediction of clamp-derived insulin
   sensitivity from the oral glucose insulin sensitivity index", which introduces PREDIM. New index entry `predim`.

Known answers are the numbers printed in the two PubMed abstracts saved in examples/fixtures (efetch XML, retrieved
2026-12-05). Every value keeps the rule of the skill: a source link and a quote found verbatim in the saved record.
PMID 29484470 is not in PMC (Europe PMC: inPMC N, checked 2026-12-05), so its formula is not recorded.
"""

from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL))
sys.path.insert(0, str(SKILL.parent.parent))
CURATED = SKILL / "data" / "curated_extractions.json"
FIXTURES = SKILL / "examples" / "fixtures"
PEA = "pea_m_value_signature_risc_ulsam"

import insulin_index_review as M  # noqa: E402


@pytest.fixture(scope="module")
def curated():
    return json.loads(CURATED.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def texts(build, fixture_source, curated):
    return build.resolve_sources(curated, fixture_source)


@pytest.fixture(scope="module")
def indices(build, curated, texts):
    return {i["id"]: i for i in build.build_indices(curated, texts)}


@pytest.fixture(scope="module")
def omics(build, curated, texts):
    return {o["id"]: o for o in build.build_omics(curated, texts)}


@pytest.fixture(scope="module")
def demo_report(tmp_path_factory):
    out = tmp_path_factory.mktemp("iir_kp")
    M.main(["--demo", "--output", str(out)])
    return (out / "report.md").read_text(encoding="utf-8"), json.loads((out / "indices.json").read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- paper 2: PREDIM
def test_predim_source_is_the_2018_diabetologia_paper(curated):
    s = curated["sources"]["pubmed:29484470"]
    assert s["doi"] == "10.1007/s00125-018-4568-4" and s["pmid"] == "29484470"
    assert s["title"] == "Prediction of clamp-derived insulin sensitivity from the oral glucose insulin sensitivity index."
    assert (FIXTURES / s["fixture"]).is_file() and s["kind"] == "pubmed_abstract"


def test_predim_record_is_a_2018_diabetologia_article(sources):
    rec = sources.parse_pubmed_xml((FIXTURES / "pubmed_29484470.xml").read_text(encoding="utf-8"))[0]
    assert rec["journal"] == "Diabetologia" and rec["year"] == "2018" and rec["pmcid"] is None


def test_predim_index_entry(indices):
    p = indices["predim"]
    assert p["name"] == "PREDIM" and p["original_paper"] == "pubmed:29484470" and p["category"] == "ogtt_index"
    assert {v["symbol"]: v["cost_tier"] for v in p["variables"]} == {
        "OGIS": "ogtt", "BMI": "anthropometric", "G120": "ogtt", "I0": "insulin"}
    for v in p["variables"]:  # each input is backed by the sentence that lists the model inputs
        ev = v["listed_as_predictor"]
        assert ev["quote_verified"] is True and "based on OGIS, BMI, 2 h glucose during OGTT and fasting insulin" in ev["quote"]


def test_predim_formula_is_not_recorded_because_the_abstract_prints_none(indices):
    f = indices["predim"]["formula"]
    assert f["status"] == "not_in_source" and f["expression"] is None and f["text"] is None
    assert f["source_is_original_paper"] is True


def test_predim_clamp_validation_and_known_numbers(indices):
    (v,) = indices["predim"]["validations"]
    assert v["clamp_validated"] is True and v["pmid"] == "29484470"
    assert "M value" in v["clamp_outcome"]["value"] and v["clamp_outcome"]["quote_verified"] is True
    stats = {s["name"]: s for s in v["statistics"]}
    assert stats["n_training"]["value"] == 359 and stats["n_validation"]["value"] == 154
    assert stats["observations_outside_limits_of_agreement"]["value"] == 9
    assert stats["equivalence_test_p_below"]["value"] == 0.0063
    assert all(s["quote_verified"] and s["scope"] == "abstract_only" for s in stats.values())
    assert v["n"]["value"] == 513 and v["n"]["derived_from_quote"] is True  # 359 + 154, as printed


# --------------------------------------------------------------------------- paper 1: proteomic signature
def test_proteomic_paper_records_platform_n_proteins_and_both_r2(omics):
    o = omics[PEA]
    assert "828 proteins" in o["platform"]["value"] and "proximity extension assay" in o["platform"]["value"]
    assert o["n"]["value"] == 966 + 745
    perf = {s["name"]: s["value"] for s in o["performance"]}
    assert (perf["R2_RISC_clinical_only"], perf["R2_RISC_with_53_proteins"]) == (0.237, 0.456)
    assert (perf["R2_ULSAM_clinical_only"], perf["R2_ULSAM_with_61_proteins"]) == (0.443, 0.632)
    assert perf["n_proteins_measured"] == 828
    assert perf["n_proteins_in_model_RISC"] == 53 and perf["n_proteins_in_model_ULSAM"] == 61
    assert all(s["quote_verified"] for s in o["performance"])


# --------------------------------------------------------------------------- the marking
def test_exactly_these_two_entries_are_marked_key_prior_work(indices, omics):
    marked = sorted([i for i, e in indices.items() if e["key_prior_work"]] + [o for o, e in omics.items() if e["key_prior_work"]])
    assert marked == sorted(["predim", PEA])
    assert all(e["key_prior_work"] is None for e in list(indices.values()) + list(omics.values())
               if e["id"] not in ("predim", PEA))


@pytest.mark.parametrize("kind,eid", [("indices", "predim"), ("omics", PEA)])
def test_mark_carries_a_verified_quoted_reason_and_says_it_is_our_classification(kind, eid, indices, omics):
    kp = (indices if kind == "indices" else omics)[eid]["key_prior_work"]
    assert kp["flag"] is True
    r = kp["reason"]
    assert r["quote_verified"] is True and r["quote"] and r["source_url"].startswith("https://pubmed.ncbi.nlm.nih.gov/")
    assert "not a claim made by the cited paper" in kp["basis"]


def test_every_new_quote_is_verbatim_in_the_saved_records(build, curated, texts):
    assert build.verify(curated, texts) == []


def test_a_reason_quote_that_is_not_in_the_record_is_reported(build, curated, texts):
    bad = copy.deepcopy(curated)
    entry = next(e for e in bad["indices"] if e["id"] == "predim")
    entry["key_prior_work"]["reason"]["quote"] = "this sentence is not in the abstract at all, anywhere"
    assert any("key_prior_work.reason" in p and "not found verbatim" in p for p in build.verify(bad, texts))


def test_curation_file_cannot_mark_without_a_quoted_reason(build):
    entry = {"id": "x", "key_prior_work": {"flag": True, "reason": {"value": "important", "source": "pubmed:1"}}}
    with pytest.raises(ValueError):
        build.validate_curation({"indices": [entry]})
    with pytest.raises(ValueError):
        build.validate_curation({"indices": [{"id": "y", "key_prior_work": {"flag": "yes", "reason": {"value": None}}}]})


# --------------------------------------------------------------------------- report.md and indices.json
def test_report_has_a_key_prior_work_section_before_the_formulas(demo_report):
    text, _ = demo_report
    assert "## Key prior work for novelty positioning" in text
    assert text.index("## Key prior work for novelty positioning") < text.index("## Formulas")
    sec = text.split("## Key prior work for novelty positioning")[1].split("\n## ")[0]
    assert "PREDIM" in sec and "pea_m_value_signature_risc_ulsam" in sec
    assert "https://pubmed.ncbi.nlm.nih.gov/29484470/" in sec and "https://pubmed.ncbi.nlm.nih.gov/37329449/" in sec
    assert "not a claim made by the cited paper" in sec


def test_report_section_shows_the_requested_numbers_with_quotes(demo_report):
    text, _ = demo_report
    sec = text.split("## Key prior work for novelty positioning")[1].split("\n## ")[0]
    for needle in ("0.237", "0.456", "0.443", "0.632", "828", "53", "61", "966", "745",       # proteomic paper
                   "359", "154", "only 9 of 154 observations outside limits of agreement",    # PREDIM
                   "OGIS", "BMI", "2 h glucose", "fasting insulin"):
        assert needle in sec, needle
    assert "formula not extracted" in sec.lower() or "no formula" in sec.lower()  # said plainly, not implied


def test_report_section_lists_only_the_marked_entries(demo_report):
    text, _ = demo_report
    sec = text.split("## Key prior work for novelty positioning")[1].split("\n## ")[0]
    for other in ("HOMA-IR", "QUICKI", "Matsuda", "SPISE", "alpha_hydroxybutyrate"):
        assert other not in sec


def test_indices_json_exposes_the_mark_for_downstream_skills(demo_report):
    _, doc = demo_report
    flagged = [i["id"] for i in doc["indices"] if i.get("key_prior_work")]
    flagged += [o["id"] for o in doc["omics_markers"] if o.get("key_prior_work")]
    assert sorted(flagged) == sorted(["predim", PEA])
    assert next(i for i in doc["indices"] if i["id"] == "predim")["variables"]  # symbols a downstream skill reads


def test_unverified_reason_is_flagged_in_the_report_not_hidden(build, curated, texts, tmp_path):
    bad = copy.deepcopy(curated)
    next(e for e in bad["indices"] if e["id"] == "predim")["key_prior_work"]["reason"]["quote"] = "a quote that is not in the record at all"
    indices = build.build_indices(bad, texts)
    omics = build.build_omics(bad, texts)
    ctx = {"indices": indices, "omics": omics, "rows": [], "candidates": [], "demo": True, "retrieved": "x", "queries": None,
           "search_pmids": [], "curated_pmids": set(), "unverified": 0, "warnings": [], "texts": texts, "curated": bad}
    text = M.write_report(tmp_path, ctx).read_text(encoding="utf-8")
    sec = text.split("## Key prior work for novelty positioning")[1].split("\n## ")[0]
    assert re.search(r"quote not verified", sec, re.I)

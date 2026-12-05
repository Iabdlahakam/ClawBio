"""Tests for iem_assess: variable mapping, participant counting and verdicts.

Known-answer tests use real GEO/PubMed responses saved in tests/fixtures/real
(URLs and capture date are in each file). Their expected values were read from
those responses, not computed with the code under test:

* GSE13070 (https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE13070,
  captured 2026-12-05): hyperinsulinemic-euglycemic clamp; biopsies from
  72 subjects; the only per-sample insulin-resistance field is the category
  "insulin resistance: IRd (insulin resistant)"; no BMI, TG, HDL or clamp value.
  The excerpt's first 12 samples carry subject 1 and subject 2, six each.
* GSE161721: insulin sensitivity is a HOMA-IR surrogate, not a clamp.
* GSE157988: clamp, 92 samples, no subject field and no clinical fields.
* GSE159527: Mus musculus (taxon in the GEO esummary).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest
from hypothesis import HealthCheck, example, given, settings
from hypothesis import strategies as st

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR))

import iem_assess as A  # noqa: E402
import iem_sources as S  # noqa: E402

REAL = Path(__file__).parent / "fixtures" / "real"
SPISE = "spise-vs-clamp"
READY, MISSING, DIFFERENT = A.READY, A.MISSING, A.DIFFERENT


# --------------------------------------------------------------------------- helpers
def sample(i, subject=None, extra=(), title=None, organism="Homo sapiens"):
    chars = []
    if subject is not None:
        chars.append(("subject", str(subject)))
    chars.extend(extra)
    return {
        "accession": f"GSM{1000 + i}", "title": title or f"sample_{i}",
        "source_name": "skeletal muscle", "organism": organism,
        "characteristics": chars, "description": "", "protocols": [],
        "library_strategy": "", "series_ids": ["GSEX"],
    }


CLAMP_DESIGN = ("Participants underwent a hyperinsulinemic-euglycemic clamp (insulin infusion "
                "40 mU/m2/min) after an overnight fast. The M-value (glucose infusion rate) is "
                "reported per participant. Blood for lipids was drawn fasting.")


def dataset(samples, design=CLAMP_DESIGN, taxon="Homo sapiens", acc="GSEX", suppl=(),
            gdstype="Expression profiling by high throughput sequencing"):
    return {
        "accession": acc, "url": f"https://example.org/geo/{acc}", "soft_url": f"https://example.org/soft/{acc}",
        "gds": {"taxon": taxon, "gdstype": gdstype, "n_samples": len(samples), "pubmedids": ["1"], "title": "t"},
        "series": {"title": "t", "summary": [], "overall_design": [design] if design else [],
                   "types": [gdstype], "supplementary_files": list(suppl), "pubmed_ids": ["1"]},
        "samples": samples,
    }


PAPER = {"pmid": "1", "title": "Paper", "abstract": "", "url": "https://example.org/pubmed/1", "n_linked_datasets": 1}

FULL = [("bmi", "31.2"), ("triglycerides (mg/dl)", "150"), ("hdl cholesterol (mg/dl)", "42"),
        ("m-value (mg/kg/min)", "5.1")]


def full_samples(n_subjects, rows_per_subject=1, drop=()):
    out, i = [], 0
    for s in range(n_subjects):
        for _ in range(rows_per_subject):
            extra = [(k, v) for k, v in FULL if A.classify_key(k) not in drop]
            out.append(sample(i, subject=f"P{s}", extra=extra))
            i += 1
    return out


def verdict(ds, paper=PAPER, analysis=SPISE, min_participants=3, curation=None):
    res = A.assess_all(paper, ds, [analysis], min_participants=min_participants, curation=curation)
    return res["verdicts"][0], res["profile"]


def check(v, name):
    return next(c for c in v["checks"] if c["name"] == name)


# --------------------------------------------------------------------------- classify_key
@pytest.mark.parametrize("key,expected", [
    ("bmi", "bmi"), ("Body Mass Index", "bmi"), ("BMI (kg/m2)", "bmi"),
    ("triglycerides (mg/dl)", "triglycerides"), ("TG", "triglycerides"), ("serum triglyceride", "triglycerides"),
    ("HDL", "hdl_cholesterol"), ("hdl-c (mmol/l)", "hdl_cholesterol"), ("HDL cholesterol", "hdl_cholesterol"),
    ("m-value (mg/kg/min)", "clamp_outcome"), ("GIR", "clamp_outcome"),
    ("glucose infusion rate", "clamp_outcome"), ("glucose disposal rate", "clamp_outcome"),
    ("subject", "subject_id"), ("patient id", "subject_id"), ("donor", "subject_id"),
    ("homa-ir", "other_is_index"), ("matsuda index", "other_is_index"),
    ("insulin resistance", "diagnosis_label"), ("type 2 diabetes status", "diagnosis_label"),
    ("disease state", "diagnosis_label"),
    ("clamp status", "timepoint_or_condition"), ("time point", "timepoint_or_condition"),
])
def test_classify_key_known_answers(key, expected):
    assert A.classify_key(key) == expected


@pytest.mark.parametrize("key", ["ldl cholesterol", "ldl-c", "non-hdl cholesterol", "tissue", "gender", "age"])
def test_classify_key_does_not_confuse_neighbours(key):
    """LDL / non-HDL must never be read as HDL; unrelated keys map to nothing."""
    assert A.classify_key(key) not in {"hdl_cholesterol", "triglycerides", "bmi", "clamp_outcome"}


def test_clamp_status_is_never_a_clamp_outcome():
    """GSE13070 has 'clamp status: preClamp'. It records biopsy timing, not a result."""
    assert A.classify_key("clamp status") != "clamp_outcome"


# --------------------------------------------------------------------------- parse_measurement
def test_bmi_without_unit_is_usable_because_bmi_is_defined_in_kg_per_m2():
    m = A.parse_measurement("bmi", "bmi", "31.2")
    assert (m["status"], m["number"], m["unit"]) == ("ok", 31.2, "kg/m2")


def test_lipid_unit_from_key_and_from_value():
    assert A.parse_measurement("triglycerides", "triglycerides (mg/dl)", "150")["unit"] == "mg/dl"
    m = A.parse_measurement("hdl_cholesterol", "hdl", "1.2 mmol/L")
    assert (m["status"], m["number"], m["unit"]) == ("ok", 1.2, "mmol/l")


def test_lipid_without_unit_is_not_guessed_from_magnitude():
    m = A.parse_measurement("hdl_cholesterol", "hdl", "45")
    assert m["status"] == "unit_missing" and m["unit"] is None


@pytest.mark.parametrize("raw", ["29.3 ± 4.1", "29.3 +/- 4.1", "mean 30", "median 28 (iqr 25-31)", "25-31", "30 (sd 4)"])
def test_group_summaries_are_rejected_as_individual_values(raw):
    assert A.parse_measurement("bmi", "bmi", raw)["status"] == "group_summary"


@pytest.mark.parametrize("raw", ["", "NA", "n/a", "nan", "inf", "-inf", "unknown", "<0.5", ">200"])
def test_non_numeric_or_censored_values_are_not_usable(raw):
    assert A.parse_measurement("bmi", "bmi", raw)["status"] in {"missing", "non_numeric", "censored"}


def test_clamp_outcome_needs_a_rate_unit():
    assert A.parse_measurement("clamp_outcome", "m-value (mg/kg/min)", "5.1")["status"] == "ok"
    assert A.parse_measurement("clamp_outcome", "m-value", "5.1")["status"] == "unit_missing"


@given(st.sampled_from(["bmi", "triglycerides", "hdl_cholesterol", "clamp_outcome"]),
       st.tuples(st.text(alphabet="0123456789. ", max_size=8), st.sampled_from(["±", "+/-"]),
                 st.text(alphabet="0123456789. ", max_size=8)).map("".join))
@example("bmi", "29 ± 3")
def test_property_group_summary_never_yields_a_number(canon, raw):
    assert A.parse_measurement(canon, canon, raw)["number"] is None


@given(st.sampled_from(["nan", "inf", "-inf", "NaN", "Infinity"]))
def test_property_nan_and_infinity_never_become_values(raw):
    m = A.parse_measurement("bmi", "bmi", raw)
    assert m["number"] is None and m["status"] != "ok"


@given(st.floats(min_value=1, max_value=100, allow_nan=False), st.sampled_from(["mg/dl", "mmol/l"]))
def test_property_valid_lipid_roundtrips(x, unit):
    m = A.parse_measurement("triglycerides", "tg", f"{x} {unit}")
    assert m["status"] == "ok" and math.isclose(m["number"], float(f"{x}"), rel_tol=1e-9) and m["unit"] == unit


# --------------------------------------------------------------------------- detect_measures
def _kinds(text):
    return {m["kind"] for m in A.detect_measures([("t", "u", text)])}


def test_detects_clamp_names_and_ignores_patch_clamp():
    assert "clamp" in _kinds("hyperinsulinaemic-euglycaemic clamp was performed")
    assert "clamp" in _kinds("Hyperinsulinemic euglycemic clamp")
    assert "clamp" not in _kinds("patch clamp recordings and voltage clamp of neurons")
    assert "clamp" not in _kinds("hypertension; a vascular clamp")


def test_detects_surrogates_and_diagnosis_separately():
    assert "homa" in _kinds("relating gene expression with HOMA-IR")
    assert "ogtt_index" in _kinds("Matsuda index from the OGTT")
    assert "diagnosis_only" in _kinds("patients with type 2 diabetes versus controls")
    assert "clamp" not in _kinds("patients with type 2 diabetes versus controls")


def test_named_clamp_outcome_detection():
    out = {m["name"] for m in A.detect_clamp_outcomes([("t", "u", "M-value and glucose infusion rate (GIR) were measured")])}
    assert {"M-value", "glucose infusion rate"} <= out


# --------------------------------------------------------------------------- real known answers
def real_dataset(acc, gse_uid, soft_name):
    soft = S.parse_soft((REAL / soft_name).read_text(encoding="utf-8"))
    gds = S.parse_gds_esummary(json.loads((REAL / "gds_esummary_real.json").read_text()))[acc]
    return {"accession": acc, "url": f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={acc}",
            "soft_url": "x", "gds": gds, "series": soft["series"], "samples": soft["samples"]}


def test_real_gse13070_is_missing_information_not_ready():
    ds = real_dataset("GSE13070", "200013070", "GSE13070_excerpt.soft")
    v, p = verdict(ds)
    assert v["verdict"] == MISSING
    assert p["measure"]["primary_kind"] == "clamp"
    # 12 biopsy rows, subjects 1 and 2 with six rows each -> 2 participants, never 12.
    assert p["n_samples"] == 12 and p["n_participants"] == 2 and p["repeated_measures"] is True
    # The IRd/NRd category is a label, not a measured clamp value or BMI/TG/HDL.
    assert p["variables"]["clamp_outcome"]["n_participants"] == 0
    assert p["variables"]["diagnosis_label"]["n_samples"] == 12
    for name in ("bmi", "triglycerides", "hdl_cholesterol"):
        assert p["variables"][name]["n_participants"] == 0
    assert "label" in check(v, "clamp_outcome")["detail"].lower()
    assert p["complete_participants"] == 0


def test_real_gse161721_homa_ir_is_a_different_question():
    ds = real_dataset("GSE161721", "200161721", "GSE161721_excerpt.soft")
    v, p = verdict(ds)
    assert v["verdict"] == DIFFERENT
    assert p["measure"]["primary_kind"] == "homa"
    c = check(v, "measure_is_clamp")
    assert c["status"] == "fail" and "HOMA-IR" in c["quote"]


def test_real_gse157988_has_no_subject_field_and_no_clinical_fields():
    ds = real_dataset("GSE157988", "200157988", "GSE157988_excerpt.soft")
    v, p = verdict(ds)
    assert v["verdict"] == MISSING
    assert p["n_participants"] is None  # no subject field: independence cannot be established
    assert p["variables"]["bmi"]["n_samples"] == 0


def test_real_mouse_series_is_a_different_question():
    gds = S.parse_gds_esummary(json.loads((REAL / "gds_esummary_real.json").read_text()))["GSE159527"]
    ds = {"accession": "GSE159527", "url": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE159527",
          "soft_url": None, "gds": gds, "series": {}, "samples": []}
    v, _ = verdict(ds)
    assert v["verdict"] == DIFFERENT and check(v, "human_participants")["status"] == "fail"


# --------------------------------------------------------------------------- verdict logic (synthetic)
def test_complete_dataset_is_ready():
    v, p = verdict(dataset(full_samples(5)))
    assert v["verdict"] == READY, [c for c in v["checks"] if c["status"] != "pass"]
    assert p["complete_participants"] == 5


def test_repeated_biopsies_count_participants_not_samples():
    ds = dataset(full_samples(5, rows_per_subject=4))
    v, p = verdict(ds)
    assert (p["n_samples"], p["n_participants"], p["complete_participants"]) == (20, 5, 5)
    v6, _ = verdict(ds, min_participants=6)
    assert v6["verdict"] == MISSING  # 20 rows must not satisfy a 6-participant minimum


def test_single_nucleus_rows_without_subject_id_are_not_participants():
    rows = [sample(i, extra=FULL, title=f"nucleus_{i}") for i in range(50)]
    design = CLAMP_DESIGN + " Single-nucleus RNA-seq."
    v, p = verdict(dataset(rows, design=design))
    assert v["verdict"] == MISSING and p["n_participants"] is None
    assert p["unit_of_observation"] == "nucleus_or_cell"


def test_diagnosis_label_cannot_stand_in_for_clamp_outcome():
    rows = [sample(i, subject=f"P{i}", extra=[("bmi", "30"), ("triglycerides (mg/dl)", "150"),
                                               ("hdl cholesterol (mg/dl)", "40"),
                                               ("disease state", "type 2 diabetes")]) for i in range(6)]
    v, p = verdict(dataset(rows))
    assert v["verdict"] == MISSING and check(v, "clamp_outcome")["status"] != "pass"
    assert "label" in check(v, "clamp_outcome")["detail"].lower()


def test_group_averages_are_not_individual_measurements():
    rows = [sample(i, subject=f"P{i}", extra=[("bmi", "29.3 ± 4.1"), ("triglycerides (mg/dl)", "150"),
                                               ("hdl cholesterol (mg/dl)", "40"), ("m-value (mg/kg/min)", "5")])
            for i in range(6)]
    v, p = verdict(dataset(rows))
    assert v["verdict"] == MISSING
    assert p["variables"]["bmi"]["n_participants"] == 0 and p["variables"]["bmi"]["group_summary_rejected"] == 6


def test_pooled_samples_are_excluded_from_participant_counts():
    rows = full_samples(4) + [sample(99, subject="POOL", title="pooled_sample_of_5", extra=FULL)]
    _, p = verdict(dataset(rows))
    assert p["n_participants"] == 4 and p["pooled_samples"] == 1


def test_missing_hdl_unit_blocks_ready():
    rows = [sample(i, subject=f"P{i}", extra=[("bmi", "30"), ("triglycerides (mg/dl)", "150"),
                                               ("hdl", "40"), ("m-value (mg/kg/min)", "5")]) for i in range(6)]
    v, _ = verdict(dataset(rows))
    assert v["verdict"] == MISSING and check(v, "units")["status"] == "fail"


def test_fasting_status_must_be_documented():
    v, _ = verdict(dataset(full_samples(5), design="Hyperinsulinemic-euglycemic clamp (40 mU/m2/min). M-value per participant."))
    assert v["verdict"] == MISSING and check(v, "sampling_conditions")["status"] != "pass"


def test_curation_with_source_and_quote_can_document_conditions():
    design = "Hyperinsulinemic-euglycemic clamp. M-value per participant."
    cur = {"GSEX": {"fasting_documented": {"source": "https://example.org/fulltext#methods",
                                          "quote": "Participants fasted overnight before blood sampling."},
                    "clamp_protocol_documented": {"source": "https://example.org/fulltext#methods",
                                                  "quote": "Insulin was infused at 40 mU/m2/min."}}}
    v, _ = verdict(dataset(full_samples(5), design=design), curation=cur)
    assert v["verdict"] == READY
    assert check(v, "sampling_conditions")["source_url"] == "https://example.org/fulltext#methods"


def test_curation_without_source_or_quote_is_rejected():
    with pytest.raises(ValueError):
        A.validate_curation({"GSEX": {"fasting_documented": {"quote": "fasted"}}})
    with pytest.raises(ValueError):
        A.validate_curation({"GSEX": {"fasting_documented": {"source": "https://x.org"}}})
    with pytest.raises(ValueError):
        A.validate_curation({"GSEX": {"unknown_field": {"source": "https://x.org", "quote": "q"}}})


def test_variables_on_different_sample_rows_link_through_subject_id():
    rows = []
    for s in range(4):
        rows.append(sample(2 * s, subject=f"P{s}", extra=[("bmi", "30"), ("m-value (mg/kg/min)", "5")]))
        rows.append(sample(2 * s + 1, subject=f"P{s}", extra=[("triglycerides (mg/dl)", "150"),
                                                              ("hdl cholesterol (mg/dl)", "40")]))
    v, p = verdict(dataset(rows))
    assert p["complete_participants"] == 4 and v["verdict"] == READY


def test_without_subject_id_variables_must_share_one_sample():
    rows = []
    for s in range(4):
        rows.append(sample(2 * s, extra=[("bmi", "30"), ("m-value (mg/kg/min)", "5")]))
        rows.append(sample(2 * s + 1, extra=[("triglycerides (mg/dl)", "150"), ("hdl cholesterol (mg/dl)", "40")]))
    _, p = verdict(dataset(rows))
    assert p["complete_participants"] == 0


def test_time_varying_values_need_a_timepoint_field():
    rows = []
    for s in range(4):
        for t in range(2):
            rows.append(sample(2 * s + t, subject=f"P{s}", extra=[
                ("bmi", str(30 + t)), ("triglycerides (mg/dl)", "150"),
                ("hdl cholesterol (mg/dl)", "40"), ("m-value (mg/kg/min)", "5")]))
    v, p = verdict(dataset(rows))
    assert v["verdict"] == MISSING and "bmi" in p["time_varying_variables"]


def test_paper_only_clamp_evidence_is_not_enough_when_paper_links_several_datasets():
    paper = dict(PAPER, abstract="We performed hyperinsulinemic-euglycemic clamps.", n_linked_datasets=3)
    v, _ = verdict(dataset(full_samples(5), design="Expression profiling."), paper=paper)
    assert v["verdict"] != READY and check(v, "measure_is_clamp")["status"] == "unknown"


def test_measure_not_stated_anywhere_is_missing_information():
    v, _ = verdict(dataset(full_samples(5), design="RNA-seq of muscle."))
    assert v["verdict"] == MISSING and check(v, "measure_is_clamp")["status"] == "unknown"


def test_cell_line_series_is_not_human_participants():
    rows = [sample(i, extra=[("cell line", "SGBS")]) for i in range(3)]
    v, _ = verdict(dataset(rows))
    assert v["verdict"] == DIFFERENT


def test_supplementary_files_are_listed_but_never_counted():
    ds = dataset(full_samples(5, drop={"bmi"}), suppl=["ftp://x/GSEX_clinical.xlsx"])
    v, p = verdict(ds)
    assert v["verdict"] == MISSING and p["variables"]["bmi"]["n_participants"] == 0
    assert "GSEX_clinical.xlsx" in check(v, "bmi")["detail"]  # pointed to, not assumed to hold BMI


def test_second_analysis_clamp_outcome_vs_expression():
    ds = dataset(full_samples(5, drop={"bmi", "triglycerides", "hdl_cholesterol"}))
    res = A.assess_all(PAPER, ds, [SPISE, "clamp-outcome-vs-expression"], min_participants=3)
    by = {v["analysis"]: v["verdict"] for v in res["verdicts"]}
    assert by[SPISE] == MISSING and by["clamp-outcome-vs-expression"] == READY


def test_unknown_analysis_is_an_error():
    with pytest.raises(ValueError):
        A.assess_all(PAPER, dataset(full_samples(3)), ["made-up"], min_participants=3)


# --------------------------------------------------------------------------- properties
VARS = ["bmi", "triglycerides", "hdl_cholesterol", "clamp_outcome"]
RANK = {MISSING: 0, READY: 1}


@settings(deadline=None, max_examples=60, suppress_health_check=[HealthCheck.too_slow])
@given(st.sets(st.sampled_from(VARS)), st.integers(3, 8))
def test_property_ready_only_when_all_four_variables_present(drop, n):
    v, _ = verdict(dataset(full_samples(n, drop=drop)))
    if drop:
        assert v["verdict"] != READY
    else:
        assert v["verdict"] == READY


@settings(deadline=None, max_examples=60, suppress_health_check=[HealthCheck.too_slow])
@given(st.sets(st.sampled_from(VARS)), st.sampled_from(VARS))
def test_property_removing_a_variable_never_improves_the_verdict(drop, extra):
    before, _ = verdict(dataset(full_samples(5, drop=drop)))
    after, _ = verdict(dataset(full_samples(5, drop=drop | {extra})))
    assert RANK[after["verdict"]] <= RANK[before["verdict"]]


@settings(deadline=None, max_examples=40)
@given(st.integers(1, 8), st.integers(1, 6))
def test_property_repeating_rows_never_adds_participants(n_subjects, reps):
    _, p1 = verdict(dataset(full_samples(n_subjects, 1)))
    _, pk = verdict(dataset(full_samples(n_subjects, reps)))
    assert p1["n_participants"] == pk["n_participants"] == n_subjects
    assert pk["complete_participants"] <= pk["n_participants"]


@settings(deadline=None, max_examples=30)
@given(st.permutations(list(range(6))))
def test_property_result_does_not_depend_on_sample_order(order):
    rows = full_samples(6, 2)
    shuffled = [rows[i] for i in order] + rows[6:]
    a, pa = verdict(dataset(rows))
    b, pb = verdict(dataset(shuffled))
    assert a["verdict"] == b["verdict"] and pa["n_participants"] == pb["n_participants"]


@settings(deadline=None, max_examples=40)
@given(st.sets(st.sampled_from(VARS)), st.booleans(), st.sampled_from(["Homo sapiens", "Mus musculus"]))
def test_property_every_verdict_has_a_reason_and_a_source_link(drop, with_design, taxon):
    ds = dataset(full_samples(4, drop=drop), design=CLAMP_DESIGN if with_design else "", taxon=taxon)
    v, _ = verdict(ds)
    assert v["checks"], "a verdict without checks cannot be audited"
    assert v["verdict"] in {READY, MISSING, DIFFERENT}
    for c in v["checks"]:
        assert c["detail"].strip() and c["source_url"].strip() and c["status"] in {"pass", "fail", "unknown"}

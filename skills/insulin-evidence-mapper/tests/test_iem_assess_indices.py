"""Index-driven analyses: required variables from indices.json, glucose/insulin mapping, FSIVGTT as a labelled secondary reference."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest
from hypothesis import given, settings, strategies as st

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR))

import iem_assess as A  # noqa: E402

DOC = json.loads((Path(__file__).parent / "fixtures" / "indices_iir_demo.json").read_text(encoding="utf-8"))
READY, MISSING, DIFFERENT = A.READY, A.MISSING, A.DIFFERENT

CLAMP_DESIGN = ("Participants underwent a hyperinsulinemic-euglycemic clamp (insulin infusion "
                "40 mU/m2/min) after an overnight fast. The M-value (glucose infusion rate) is "
                "reported per participant. Blood for lipids was drawn fasting.")
PAPER = {"pmid": "1", "title": "Paper", "abstract": "", "url": "https://example.org/pubmed/1", "n_linked_datasets": 1}


def sample(i, subject=None, extra=(), organism="Homo sapiens"):
    chars = ([("subject", str(subject))] if subject is not None else []) + list(extra)
    return {"accession": f"GSM{1000 + i}", "title": f"sample_{i}", "source_name": "skeletal muscle",
            "organism": organism, "characteristics": chars, "description": "", "protocols": [],
            "library_strategy": "", "series_ids": ["GSEX"]}


def dataset(samples, design=CLAMP_DESIGN, taxon="Homo sapiens", acc="GSEX",
            gdstype="Expression profiling by high throughput sequencing"):
    return {"accession": acc, "url": f"https://example.org/geo/{acc}", "soft_url": f"https://example.org/soft/{acc}",
            "gds": {"taxon": taxon, "gdstype": gdstype, "n_samples": len(samples), "pubmedids": ["1"], "title": "t"},
            "series": {"title": "t", "summary": [], "overall_design": [design] if design else [],
                       "types": [gdstype], "supplementary_files": [], "pubmed_ids": ["1"]},
            "samples": samples}


HOMA = [("fasting insulin (uU/ml)", "12.5"), ("fasting glucose (mg/dl)", "96"), ("m-value (mg/kg/min)", "5.1")]
IVGTT_DESIGN = ("Participants underwent a frequently sampled intravenous glucose tolerance test (FSIVGTT) "
                "after an overnight fast; insulin sensitivity (Si) was derived with the minimal model.")


def rows(n, extra, design=CLAMP_DESIGN, **kw):
    return dataset([sample(i, subject=f"P{i}", extra=extra) for i in range(n)], design=design, **kw)


def run(ds, analysis, **kw):
    res = A.assess_all(PAPER, ds, [analysis], min_participants=3, indices=DOC, **kw)
    return res["verdicts"][0]


def chk(v, name):
    return next(c for c in v["checks"] if c["name"] == name)


# --------------------------------------------------------------------------- key mapping
@pytest.mark.parametrize("key,expected", [
    ("fasting glucose", "fasting_glucose"), ("FPG (mg/dl)", "fasting_glucose"), ("plasma glucose", "fasting_glucose"),
    ("fasting insulin", "fasting_insulin"), ("insulin (uU/ml)", "fasting_insulin"), ("serum insulin", "fasting_insulin"),
    ("Si (min-1 per uU/ml)", "fsivgtt_si"), ("minimal model Si", "fsivgtt_si"), ("fsivgtt si", "fsivgtt_si"),
    # neighbours that must NOT move
    ("glucose infusion rate", "clamp_outcome"), ("glucose disposal rate", "clamp_outcome"),
    ("glucose tolerance status", "diagnosis_label"), ("insulin resistance", "diagnosis_label"),
    ("insulin sensitivity index", "other_is_index"), ("isi", "other_is_index"), ("homa-ir", "other_is_index"),
])
def test_classify_key_new_variables_and_neighbours(key, expected):
    assert A.classify_key(key) == expected


def test_glucose_and_insulin_units_are_checked_not_guessed():
    ok = A.parse_measurement("fasting_glucose", "glucose (mmol/l)", "5.4")
    assert ok["status"] == "ok" and ok["unit"] == "mmol/l"
    assert A.parse_measurement("fasting_glucose", "glucose", "96")["status"] == "unit_missing"
    assert A.parse_measurement("fasting_glucose", "glucose (mg/kg)", "96")["status"] == "unit_unrecognised"
    for u in ("uU/ml", "mIU/l", "pmol/l"):
        assert A.parse_measurement("fasting_insulin", f"insulin ({u})", "12")["status"] == "ok"
    assert A.parse_measurement("fasting_insulin", "insulin", "12")["status"] == "unit_missing"


def test_fsivgtt_si_needs_a_per_minute_unit():
    assert A.parse_measurement("fsivgtt_si", "Si (10-4 min-1/(uU/ml))", "3.2")["status"] == "ok"
    assert A.parse_measurement("fsivgtt_si", "Si", "3.2")["status"] == "unit_missing"


# --------------------------------------------------------------------------- index-driven verdicts
def test_homa_ir_vs_clamp_ready_when_its_variables_and_clamp_outcome_are_present():
    v = run(rows(5, HOMA), "homa-ir-vs-clamp")
    assert v["verdict"] == READY


def test_homa_ir_does_not_ask_for_lipids_or_bmi():
    v = run(rows(5, HOMA), "homa-ir-vs-clamp")
    names = {c["name"] for c in v["checks"]}
    assert {"fasting_glucose", "fasting_insulin", "clamp_outcome"} <= names
    assert not names & {"bmi", "triglycerides", "hdl_cholesterol"}


def test_spise_dataset_is_not_ready_for_homa_ir():
    spise_cols = [("bmi", "31"), ("triglycerides (mg/dl)", "150"), ("hdl cholesterol (mg/dl)", "42"),
                  ("m-value (mg/kg/min)", "5.1")]
    ds = rows(5, spise_cols)
    assert run(ds, "spise-vs-clamp")["verdict"] == READY
    v = run(ds, "homa-ir-vs-clamp")
    assert v["verdict"] == MISSING and chk(v, "fasting_insulin")["status"] == "fail"


def test_required_variables_come_from_the_indices_document():
    changed = copy.deepcopy(DOC)
    for e in changed["indices"]:
        if e["id"] == "spise":
            e["variables"] = [x for x in e["variables"] if x["symbol"] != "HDL_C"]
    ds = rows(5, [("bmi", "31"), ("triglycerides (mg/dl)", "150"), ("m-value (mg/kg/min)", "5.1")])
    res = A.assess_all(PAPER, ds, ["spise-vs-clamp"], min_participants=3, indices=changed)
    assert res["verdicts"][0]["verdict"] == READY
    res2 = A.assess_all(PAPER, ds, ["spise-vs-clamp"], min_participants=3, indices=DOC)
    assert res2["verdicts"][0]["verdict"] == MISSING


def test_index_with_unreadable_variables_can_never_be_ready():
    v = run(rows(5, HOMA), "matsuda-isi-vs-clamp")
    c = chk(v, "unreadable_variables")
    assert c["status"] == "unknown" and "G_mean" in c["detail"]
    assert v["verdict"] == MISSING


def test_analysis_removed_and_unknown_are_errors():
    for bad in ("clamp-outcome-vs-expression", "made-up"):
        with pytest.raises(ValueError):
            A.assess_all(PAPER, rows(3, HOMA), [bad], min_participants=3, indices=DOC)


def test_default_indices_are_loaded_when_none_given():
    res = A.assess_all(PAPER, rows(5, HOMA), ["homa-ir-vs-clamp"], min_participants=3)
    assert res["verdicts"][0]["verdict"] == READY


# --------------------------------------------------------------------------- FSIVGTT secondary reference
SI = [("bmi", "31"), ("triglycerides (mg/dl)", "150"), ("hdl cholesterol (mg/dl)", "42"),
      ("Si (10-4 min-1/(uU/ml))", "3.2")]


def test_fsivgtt_reference_is_labelled_not_clamp_and_can_be_ready():
    v = run(rows(5, SI, design=IVGTT_DESIGN), "spise-vs-fsivgtt")
    assert v["verdict"] == READY
    assert v["reference"] == "fsivgtt" and "not a clamp" in v["reference_label"].lower()
    assert "not a clamp" in chk(v, "measure_is_fsivgtt")["detail"].lower()


def test_fsivgtt_dataset_is_still_a_different_question_for_the_clamp_analysis():
    v = run(rows(5, SI, design=IVGTT_DESIGN), "spise-vs-clamp")
    assert v["verdict"] == DIFFERENT
    assert chk(v, "measure_is_clamp")["status"] == "fail"


def test_clamp_dataset_is_a_different_question_for_the_fsivgtt_analysis():
    v = run(rows(5, [("bmi", "31"), ("m-value (mg/kg/min)", "5.1")]), "spise-vs-fsivgtt")
    assert v["verdict"] == DIFFERENT
    assert "clamp" in chk(v, "measure_is_fsivgtt")["detail"].lower()


def test_fsivgtt_si_without_unit_blocks_ready():
    cols = [x for x in SI if not x[0].startswith("Si")] + [("Si", "3.2")]
    assert run(rows(5, cols, design=IVGTT_DESIGN), "spise-vs-fsivgtt")["verdict"] == MISSING


def test_group_mean_si_is_not_an_individual_value():
    cols = [x for x in SI if not x[0].startswith("Si")] + [("Si (10-4 min-1/(uU/ml))", "3.2 ± 1.1")]
    v = run(rows(5, cols, design=IVGTT_DESIGN), "spise-vs-fsivgtt")
    assert v["verdict"] == MISSING and chk(v, "fsivgtt_si")["status"] == "fail"


# --------------------------------------------------------------------------- properties
VAR_COLS = {"fasting_insulin": ("fasting insulin (uU/ml)", "12.5"), "fasting_glucose": ("fasting glucose (mg/dl)", "96"),
            "clamp_outcome": ("m-value (mg/kg/min)", "5.1")}


@settings(deadline=None, max_examples=25)
@given(drop=st.sampled_from(sorted(VAR_COLS)), n=st.integers(3, 6))
def test_property_dropping_a_required_variable_never_gives_ready(drop, n):
    cols = [c for k, c in VAR_COLS.items() if k != drop]
    assert run(rows(n, cols), "homa-ir-vs-clamp")["verdict"] != READY


@settings(deadline=None, max_examples=25)
@given(st.sampled_from(["spise", "homa-ir", "quicki", "tyg", "tyg-bmi", "mets-ir", "tg-hdl-ratio"]))
def test_property_fsivgtt_data_is_never_ready_as_a_clamp(slug):
    cols = [("bmi", "31"), ("triglycerides (mg/dl)", "150"), ("hdl cholesterol (mg/dl)", "42"),
            ("fasting insulin (uU/ml)", "12"), ("fasting glucose (mg/dl)", "96"), ("Si (10-4 min-1/(uU/ml))", "3.2")]
    assert run(rows(5, cols, design=IVGTT_DESIGN), f"{slug}-vs-clamp")["verdict"] == DIFFERENT

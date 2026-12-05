"""Tests for iem_indices: required variables come from insulin-index-review's indices.json, never hard-coded."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest
from hypothesis import given, settings, strategies as st

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR))
import importlib.util  # noqa: E402


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SKILL_DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


I = _load("iem_indices")
FIX = Path(__file__).resolve().parent / "fixtures" / "indices_iir_demo.json"
DOC = json.loads(FIX.read_text(encoding="utf-8"))


# Known answers: the variables each formula uses, from the formulas' own source papers.
# SPISE = 600 x HDL-C^0.185 / (TG^0.2 x BMI^1.338)   (Dasgupta et al., Clin Chem 2016, PMID 27471037)
# HOMA-IR = fasting insulin x fasting glucose / 22.5 (Matthews et al., Diabetologia 1985, PMID 3899825)
# TyG = ln(TG x fasting glucose / 2)                  (Simental-Mendia et al., 2008)
@pytest.mark.parametrize("index_id,expected", [
    ("spise", {"bmi", "triglycerides", "hdl_cholesterol"}),
    ("homa_ir", {"fasting_insulin", "fasting_glucose"}),
    ("quicki", {"fasting_insulin", "fasting_glucose"}),
    ("tyg", {"triglycerides", "fasting_glucose"}),
    ("tyg_bmi", {"triglycerides", "fasting_glucose", "bmi"}),
    ("tg_hdl_ratio", {"triglycerides", "hdl_cholesterol"}),
    ("mets_ir", {"fasting_glucose", "triglycerides", "bmi", "hdl_cholesterol"}),
])
def test_required_variables_known_answers(index_id, expected):
    idx = I.get_index(DOC, index_id)
    req = I.requirements(idx)
    assert set(req["mapped"]) == expected
    assert req["unmapped"] == []


def test_ogtt_variables_are_reported_as_unmapped_not_dropped():
    req = I.requirements(I.get_index(DOC, "matsuda_isi"))
    assert set(req["mapped"]) == {"fasting_glucose", "fasting_insulin"}
    assert {u["symbol"] for u in req["unmapped"]} == {"G_mean", "I_mean"}
    assert all(u["reason"] for u in req["unmapped"])


def test_ambiguous_symbols_are_unmapped():
    req = I.requirements(I.get_index(DOC, "avignon"))
    assert req["mapped"] == []
    assert {u["symbol"] for u in req["unmapped"]} == {"I", "G", "VD"}


def test_spise_vs_clamp_is_resolved_through_indices_json_not_a_constant():
    changed = copy.deepcopy(DOC)
    for idx in changed["indices"]:
        if idx["id"] == "spise":
            idx["variables"] = [v for v in idx["variables"] if v["symbol"] != "HDL_C"]
    idx, ref = I.parse_analysis("spise-vs-clamp", changed)
    assert ref == "clamp"
    assert set(I.requirements(idx)["mapped"]) == {"bmi", "triglycerides"}


@pytest.mark.parametrize("analysis,index_id,ref", [
    ("spise-vs-clamp", "spise", "clamp"), ("homa-ir-vs-clamp", "homa_ir", "clamp"),
    ("tyg-bmi-vs-clamp", "tyg_bmi", "clamp"), ("spise-vs-fsivgtt", "spise", "fsivgtt"),
])
def test_parse_analysis(analysis, index_id, ref):
    idx, r = I.parse_analysis(analysis, DOC)
    assert (idx["id"], r) == (index_id, ref)


@pytest.mark.parametrize("bad", ["made-up", "spise-vs-ogtt", "nonexistent-vs-clamp", "clamp-outcome-vs-expression", "", "-vs-clamp"])
def test_unknown_analysis_is_an_error(bad):
    with pytest.raises(ValueError):
        I.parse_analysis(bad, DOC)


def test_clamp_outcome_vs_expression_is_gone():
    assert "clamp-outcome-vs-expression" not in I.available_analyses(DOC)


def test_available_analyses_lists_every_index_for_both_references():
    a = I.available_analyses(DOC)
    assert "spise-vs-clamp" in a and "spise-vs-fsivgtt" in a and "homa-ir-vs-clamp" in a
    assert len(a) == 2 * len(DOC["indices"])


def test_reference_labels_say_fsivgtt_is_not_clamp():
    assert "not a clamp" in I.reference_label("fsivgtt").lower()
    assert I.reference_label("clamp").lower().startswith("hyperinsulinemic")


@pytest.mark.parametrize("bad", [{}, {"indices": []}, {"indices": "x"}, {"schema": "x", "indices": [{"id": "a"}]}, [], "text"])
def test_malformed_indices_json_is_rejected(bad):
    with pytest.raises(ValueError):
        I.validate_indices(bad)


def test_load_indices_reports_missing_file(tmp_path):
    with pytest.raises(ValueError, match="indices.json"):
        I.load_indices(tmp_path / "nope.json")


def test_load_indices_roundtrip(tmp_path):
    p = tmp_path / "indices.json"
    p.write_text(json.dumps(DOC), encoding="utf-8")
    assert I.load_indices(p)["indices"][0]["id"] == DOC["indices"][0]["id"]


def test_default_indices_uses_env_override_and_records_provenance():
    doc, meta = I.default_indices()
    assert meta["source"] == "IEM_INDICES_JSON" and meta["generated_by"].startswith("insulin-index-review")
    assert meta["records_retrieved"]


@settings(deadline=None, max_examples=60)
@given(st.sampled_from([i["id"] for i in DOC["indices"]]))
def test_property_no_variable_is_silently_dropped(index_id):
    idx = I.get_index(DOC, index_id)
    req = I.requirements(idx)
    symbols = {v["symbol"] for v in idx["variables"]}
    mapped_syms = set(req["mapped_symbols"])
    assert mapped_syms | {u["symbol"] for u in req["unmapped"]} == symbols

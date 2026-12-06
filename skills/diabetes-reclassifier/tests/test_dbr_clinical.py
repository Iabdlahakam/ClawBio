"""dbr_clinical: routine clinical data in, ONE prioritised 'what to confirm next' out; never a medicine decision.

Rule sources (ISPAD Clinical Practice Consensus Guidelines 2022, Greeley et al., doi:10.1111/pedi.13426) are verified quotes.
"""

import copy
import re

import pytest
from hypothesis import given, settings, strategies as st

FORBIDDEN = re.compile(r"\b(sulfonylureas?|metformin|glibenclamide|gliclazide|semaglutide|tirzepatide|prescrib\w*|dos(?:e|es|age|ing)|discontinu\w*|"
                       r"(?:start|stop|switch|begin|cease)\w*\s+(?:a|an|the|taking|to|on)\b|medications?|therap\w+|insulin\s+(?:pump|injection|treatment))\b", re.I)
NO_FINDING = {"status": "SCREENED", "findings": []}
LP = {"status": "SCREENED", "findings": [{"gene": "GCK", "vcv": "VCV004887955", "classification": "Likely pathogenic", "grade": "EXPERT_PANEL"}]}
VUS = {"status": "SCREENED", "findings": [{"gene": "GCK", "vcv": "VCV1", "classification": "Uncertain significance", "grade": "EXPERT_PANEL"}]}
REFUSED = {"status": "REFUSED", "findings": []}
T1D_NONE = {"verdict": "ABSTAIN", "lo": None}
T1D_HIGH = {"verdict": "REPORT", "lo": 15.2}
T1D_MID = {"verdict": "REPORT", "lo": 9.0}


def rec(clinical, verified, mono=NO_FINDING, t1d=T1D_NONE, **kw):
    c = clinical.Clinical(**kw)
    return clinical.recommend(c, mono, t1d, verified)


@pytest.mark.parametrize("kw,mono,t1d,expected", [
    (dict(autoantibodies="positive"), LP, T1D_NONE, "CONFIRM_VARIANT"),                                           # a concrete expert-panel finding comes first
    (dict(age_at_diagnosis=0.3, autoantibodies="positive"), NO_FINDING, T1D_HIGH, "CONFIRM_MONOGENIC_TESTING_NEONATAL"),   # < 6 months, whatever the antibodies
    (dict(autoantibodies="negative", family_history="parent_and_relatives"), NO_FINDING, T1D_NONE, "CONFIRM_MODY_TESTING"),
    (dict(autoantibodies="negative", c_peptide="detectable", diabetes_duration_years=7), NO_FINDING, T1D_NONE, "CONFIRM_MODY_TESTING"),
    (dict(autoantibodies="unknown"), NO_FINDING, T1D_HIGH, "CONFIRM_AUTOANTIBODIES"),
    (dict(autoantibodies="negative"), NO_FINDING, T1D_HIGH, "REPEAT_AUTOANTIBODIES"),
    (dict(autoantibodies="negative"), NO_FINDING, T1D_MID, "NO_PRIORITY_TEST"),
    (dict(autoantibodies="positive"), NO_FINDING, T1D_HIGH, "NO_PRIORITY_TEST"),
    (dict(autoantibodies="positive"), VUS, T1D_NONE, "NO_PRIORITY_TEST"),                                         # a VUS is not a finding to confirm
])
def test_priority_order(clinical, verified, kw, mono, t1d, expected):
    assert rec(clinical, verified, mono, t1d, **kw)["recommendation"]["id"] == expected


def test_exactly_one_recommendation_and_the_other_applicable_rules_are_only_listed_by_id(clinical, verified):
    r = rec(clinical, verified, LP, T1D_HIGH, age_at_diagnosis=0.2, autoantibodies="negative", family_history="parent_and_relatives")
    assert isinstance(r["recommendation"], dict) and r["recommendation"]["id"] == "CONFIRM_VARIANT"
    assert {"CONFIRM_MONOGENIC_TESTING_NEONATAL", "CONFIRM_MODY_TESTING"} <= set(r["also_applied"])


def test_obesity_never_removes_a_monogenic_recommendation(clinical, verified):
    r = rec(clinical, verified, autoantibodies="negative", family_history="parent_and_relatives", bmi=41.0)
    assert r["recommendation"]["id"] == "CONFIRM_MODY_TESTING"
    assert any("obesity" in b["quote"] for b in r["recommendation"]["basis"] + r["context"])


def test_a_refused_screen_is_never_read_as_a_negative_one(clinical, verified):
    r = rec(clinical, verified, REFUSED, T1D_NONE, autoantibodies="positive")
    assert r["recommendation"]["id"] == "NO_PRIORITY_TEST" and any("not screened" in n.lower() for n in r["notes"])


def test_every_rule_that_cites_a_source_carries_its_verified_quote(clinical, verified):
    r = rec(clinical, verified, autoantibodies="negative", family_history="parent_and_relatives")
    basis = r["recommendation"]["basis"]
    assert basis and all(b["verified"] and b["quote"] for b in basis)


def test_a_rule_whose_source_quote_was_withheld_does_not_fire(clinical, verified):
    broken = copy.deepcopy(verified)
    broken["clinical"]["neonatal"]["verified"] = False
    r = rec(clinical, broken, age_at_diagnosis=0.2, autoantibodies="positive")
    assert r["recommendation"]["id"] == "NO_PRIORITY_TEST" and any("withheld" in n for n in r["notes"])


def test_design_choices_are_flagged_as_such(clinical, verified):
    r = rec(clinical, verified, autoantibodies="negative", t1d=T1D_HIGH)
    assert r["recommendation"]["id"] == "REPEAT_AUTOANTIBODIES" and r["recommendation"]["design_choice"] is True
    assert rec(clinical, verified, autoantibodies="unknown")["recommendation"]["design_choice"] in (True, False)


def test_high_t1d_score_threshold_is_the_published_table_1_row_for_the_median_t1d_case(clinical, verified):
    assert clinical.high_grs2_threshold(verified) == 14.60


@pytest.mark.parametrize("kw", [dict(age_at_diagnosis=-1), dict(bmi=0), dict(bmi=250), dict(autoantibodies="maybe"), dict(c_peptide="high"),
                                dict(family_history="some"), dict(diabetes_duration_years=-2), dict(age_at_diagnosis=float("nan"))])
def test_invalid_clinical_input_is_refused(clinical, kw):
    with pytest.raises(ValueError):
        clinical.Clinical(**kw)


@settings(deadline=None, max_examples=120)
@given(st.one_of(st.none(), st.floats(0, 90)), st.one_of(st.none(), st.floats(10, 70)), st.sampled_from(["positive", "negative", "unknown"]),
       st.sampled_from(["detectable", "undetectable", "unknown"]), st.sampled_from(["parent_and_relatives", "none", "unknown"]),
       st.one_of(st.none(), st.floats(0, 60)), st.sampled_from([NO_FINDING, LP, VUS, REFUSED]), st.sampled_from([T1D_NONE, T1D_HIGH, T1D_MID]))
def test_no_recommendation_ever_mentions_a_medicine_or_a_dosing_action(clinical, verified, age, bmi, ab, cp, fh, dur, mono, t1d):
    r = rec(clinical, verified, mono, t1d, age_at_diagnosis=age, bmi=bmi, autoantibodies=ab, c_peptide=cp, family_history=fh, diabetes_duration_years=dur)
    text = " ".join([r["recommendation"]["text"], *r["notes"], *(b["quote"] for b in r["recommendation"]["basis"])])
    assert not FORBIDDEN.search(text), text


@pytest.mark.parametrize("age,expected", [(0.0, "CONFIRM_MONOGENIC_TESTING_NEONATAL"), (0.49, "CONFIRM_MONOGENIC_TESTING_NEONATAL"),
                                         (0.5, "NO_PRIORITY_TEST"), (2.0, "NO_PRIORITY_TEST"), (14.0, "NO_PRIORITY_TEST")])
def test_the_neonatal_rule_is_strictly_under_six_months(clinical, verified, age, expected):
    """ISPAD 2022 (verified quote): 'All infants diagnosed under 6 months'. 0.5 year is exactly 6 months, which is not before it."""
    assert rec(clinical, verified, autoantibodies="positive", age_at_diagnosis=age)["recommendation"]["id"] == expected

"""Transferability gate (prs-applicability-gate pattern: deterministic, reason codes, rule trace)."""

import pytest


def variant(verified, rsid):
    return next(v for v in verified["variants"] if v["rsid"] == rsid)


@pytest.fixture
def anc(ancestry):
    return lambda sp, method="self_report": ancestry.AncestryCall(method=method, superpop=sp)


@pytest.mark.parametrize("rsid,sp,verdict,code", [
    ("rs10305420", "EUR", "REPORT", "DISCOVERY_MATCH"),
    ("rs10305420", "AFR", "RAW_ONLY", "DIRECTIONAL_ONLY"),
    ("rs10305420", "EAS", "RAW_ONLY", "DIRECTIONAL_ONLY"),
    ("rs10305420", "SAS", "RAW_ONLY", "DIRECTIONAL_ONLY"),
    ("rs10305420", "AMR", "RAW_ONLY", "DIRECTIONAL_ONLY"),
    ("rs10305420", "MID", "RAW_ONLY", "DIRECTIONAL_ONLY"),
    ("rs1800437", "AMR", "RAW_ONLY", "DIRECTIONAL_ONLY"),
    ("rs1800437", "AFR", "ABSTAIN", "FAR_FROM_DISCOVERY"),
    ("rs11760106", "EAS", "ABSTAIN", "FAR_FROM_DISCOVERY"),
    ("rs9357296", "MID", "ABSTAIN", "FAR_FROM_DISCOVERY"),
    ("rs140226575", "AMR", "REPORT", "REPLICATED_SIMILAR_EFFECT"),
    ("rs140226575", "SAS", "ABSTAIN", "FAR_FROM_DISCOVERY"),
])
def test_verdict_table(gate, verified, anc, rsid, sp, verdict, code):
    r = gate.transfer_verdict(variant(verified, rsid), anc(sp))
    assert (r["verdict"], r["reason_code"]) == (verdict, code)
    assert r["trace"], "every verdict carries its rule trace"


def test_unknown_ancestry_abstains(gate, verified, anc):
    r = gate.transfer_verdict(variant(verified, "rs10305420"), anc(None, "unknown"))
    assert (r["verdict"], r["reason_code"]) == ("ABSTAIN", "ANCESTRY_UNKNOWN")


def test_uncertain_inference_abstains(gate, verified, ancestry):
    a = ancestry.AncestryCall(method="inferred", superpop="EUR", posterior={"EUR": 0.6, "SAS": 0.4}, confidence="low")
    r = gate.transfer_verdict(variant(verified, "rs10305420"), a)
    assert (r["verdict"], r["reason_code"]) == ("ABSTAIN", "ANCESTRY_UNCERTAIN")


def test_worst_verdict_wins(gate):
    assert gate.worst(["REPORT", "RAW_ONLY", "REPORT"]) == "RAW_ONLY"
    assert gate.worst(["REPORT", "ABSTAIN", "RAW_ONLY"]) == "ABSTAIN"
    assert gate.worst([]) == "ABSTAIN"


@pytest.mark.parametrize("top,verdict,code", [(0.89, "ABSTAIN", "ANCESTRY_UNCERTAIN"), (0.5, "ABSTAIN", "ANCESTRY_UNCERTAIN"),
                                              (0.9, "REPORT", "DISCOVERY_MATCH"), (0.97, "REPORT", "DISCOVERY_MATCH")])
def test_the_posterior_floor_alone_decides_even_when_confidence_is_not_low(gate, verified, ancestry, top, verdict, code):
    """The 0.9 floor is the skill's stated design choice (SKILL.md). A mutation check found the suite never exercised it
    without confidence == 'low', so removing the floor went unnoticed."""
    a = ancestry.AncestryCall(method="inferred", superpop="EUR", posterior={"EUR": top, "SAS": 1 - top}, confidence="high")
    r = gate.transfer_verdict(variant(verified, "rs10305420"), a)
    assert (r["verdict"], r["reason_code"]) == (verdict, code)

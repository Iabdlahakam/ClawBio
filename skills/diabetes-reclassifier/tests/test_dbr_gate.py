"""dbr_gate: a score calibrated in one population is not reported for a person whose inferred ancestry is unlike it.

Each rule is backed by a verified quote from the source (Sharp 2019, Udler 2018); if a quote is withheld the gate abstains.
"""

import copy

import pytest


def anc(ancestry, method="self_report", sp="EUR", posterior=None, confidence=None):
    return ancestry.AncestryCall(method, sp, posterior, confidence)


@pytest.mark.parametrize("sp,verdict,reason", [
    ("EUR", "REPORT", "DISCOVERY_MATCH"),
    ("AMR", "RAW_ONLY", "DIRECTIONAL_ONLY"),
    ("AFR", "ABSTAIN", "FAR_FROM_DISCOVERY"),
    ("SAS", "ABSTAIN", "EVIDENCE_UNPUBLISHED"),
    ("EAS", "ABSTAIN", "FAR_FROM_DISCOVERY"),
    ("MID", "ABSTAIN", "FAR_FROM_DISCOVERY"),
])
def test_t1d_verdict_by_ancestry(gate, ancestry, verified, sp, verdict, reason):
    v = gate.t1d_verdict(verified, anc(ancestry, sp=sp))
    assert (v["verdict"], v["reason_code"]) == (verdict, reason)
    assert v["trace"]


def test_unknown_ancestry_abstains_for_every_component(gate, ancestry, verified):
    unknown = ancestry.AncestryCall("unknown", None)
    assert gate.t1d_verdict(verified, unknown)["reason_code"] == "ANCESTRY_UNKNOWN"
    assert gate.partition_verdict(verified, unknown)["verdict"] == "ABSTAIN"


def test_inferred_ancestry_below_the_posterior_floor_abstains(gate, ancestry, verified):
    low = ancestry.AncestryCall("inferred", "EUR", {"EUR": 0.62, "AMR": 0.38}, "medium")
    assert gate.t1d_verdict(verified, low)["reason_code"] == "ANCESTRY_UNCERTAIN"
    ok = ancestry.AncestryCall("inferred", "EUR", {"EUR": 0.97, "AMR": 0.03}, "high")
    assert gate.t1d_verdict(verified, ok)["verdict"] == "REPORT"


def test_partition_is_reported_for_european_only(gate, ancestry, verified):
    assert gate.partition_verdict(verified, anc(ancestry, sp="EUR"))["verdict"] == "REPORT"
    for sp in ("AFR", "AMR", "SAS", "EAS", "MID"):
        assert gate.partition_verdict(verified, anc(ancestry, sp=sp))["verdict"] == "ABSTAIN", sp


def test_a_withheld_supporting_quote_makes_the_gate_abstain_even_for_european(gate, ancestry, verified):
    broken = copy.deepcopy(verified)
    broken["t1d"]["european_discovery"]["verified"] = False
    assert gate.t1d_verdict(broken, anc(ancestry, sp="EUR"))["reason_code"] == "SOURCE_VALUE_WITHHELD"


def test_monogenic_screen_is_refused_for_array_data_and_allowed_for_sequence_data(gate):
    assert gate.assay_verdict("array")["reason_code"] == "ARRAY_CANNOT_COVER_CODING_REGIONS"
    assert gate.assay_verdict("array")["verdict"] == "ABSTAIN"
    assert gate.assay_verdict("vcf")["verdict"] == "REPORT"


def test_self_report_mid_is_honoured_over_a_confident_inference(ancestry):
    call = ancestry.call_ancestry({}, "MID")
    assert (call.method, call.superpop) == ("self_report_mid_override", "MID")


def test_unknown_self_report_value_is_refused(ancestry):
    with pytest.raises(ValueError):
        ancestry.call_ancestry({}, "MARTIAN")


def test_no_self_report_and_no_inference_is_unknown(ancestry):
    call = ancestry.call_ancestry({}, None)
    assert (call.method, call.superpop) == ("unknown", None)


def test_the_type_1_score_is_unsupported_for_array_input_with_the_reason(gate):
    v = gate.t1d_input_verdict("array", ["rs12527228", "rs1794265", "rs17843689", "rs9275490"])
    assert (v["verdict"], v["reason_code"]) == ("UNSUPPORTED", "ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE")
    text = " ".join(v["trace"])
    assert "rs17843689" in text and "rs12527228" in text and "rs1794265" in text and "rs9275490" in text and "REF" in text


def test_the_type_1_score_is_supported_for_a_vcf(gate):
    v = gate.t1d_input_verdict("vcf", ["rs17843689"])
    assert (v["verdict"], v["reason_code"]) == ("SUPPORTED", "VCF_CARRIES_REF")


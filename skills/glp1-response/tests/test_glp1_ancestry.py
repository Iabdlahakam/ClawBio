"""Ancestry comes from the genotype itself (chained to ancestry-risk-profiler's inference); self-report is a stated fallback."""

import pytest

from glp1_testkit import load


def synthetic_panel(n=32):
    """SYNTHETIC panel (invented frequencies) with n high-Fst markers: alt is common in AFR only."""
    panel = {}
    for i in range(n):
        panel[f"rsSYN{i}"] = {"ref": "A", "alt": "G", "AFR": 0.95, "AMR": 0.50, "EAS": 0.05, "EUR": 0.05, "SAS": 0.05}
    return panel


def test_inference_is_used_when_the_chained_skill_can_make_it(ancestry):
    genos = {f"rsSYN{i}": "GG" for i in range(32)}
    a = ancestry.call_ancestry(genos, self_reported=None, panel=synthetic_panel())
    assert a.method == "inferred" and a.superpop == "AFR" and a.aim_coverage == 32
    assert a.posterior["AFR"] > 0.99


def test_inference_beats_a_contradicting_self_report_and_says_so(ancestry):
    genos = {f"rsSYN{i}": "GG" for i in range(32)}
    a = ancestry.call_ancestry(genos, self_reported="EUR", panel=synthetic_panel())
    assert a.method == "inferred" and a.superpop == "AFR"
    assert any("disagrees" in n for n in a.notes)


def test_self_report_is_only_a_fallback_after_failed_inference(ancestry):
    a = ancestry.call_ancestry({}, self_reported="EAS")                       # bundled panel: too few markers
    assert a.method == "self_report" and a.superpop == "EAS"
    assert any("inference failed" in n.lower() for n in a.notes)


def test_no_inference_and_no_self_report_is_unknown(ancestry):
    a = ancestry.call_ancestry({}, self_reported=None)
    assert a.method == "unknown" and a.superpop is None


def test_the_bundled_panel_cannot_infer_from_a_dtc_file(ancestry):
    """The repo's own floor is 30 high-Fst markers and the bundled panel has 5, so inference fails by design."""
    a = ancestry.call_ancestry({"rs1426654": "AA", "rs16891982": "GG"}, self_reported=None)
    assert a.method == "unknown" and a.aim_coverage < 30


def test_invalid_self_report_is_refused(ancestry):
    with pytest.raises(ValueError):
        ancestry.call_ancestry({}, self_reported="MARS")


def test_middle_eastern_self_report_is_honoured_because_the_panel_has_no_such_class(ancestry):
    genos = {f"rsSYN{i}": "AA" for i in range(32)}                              # inference says EUR/EAS/SAS-like
    a = ancestry.call_ancestry(genos, self_reported="MID", panel=synthetic_panel())
    assert a.superpop == "MID" and a.method == "self_report_mid_override"

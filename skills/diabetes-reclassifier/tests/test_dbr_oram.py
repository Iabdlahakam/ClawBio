"""dbr_oram: the 30-variant type 1 diabetes genetic risk score of Oram 2016 (Diabetes Care 39:337-44), with Patel 2016
(Diabetes 65:2094-9) for the MODY-versus-T1D discrimination.

The 30 weights are in a source that is not open access, so the shipped curation withholds them and the score is WITHHELD.
Everything that does not need the weights (published AUCs, cut-offs, the ancestry gate, the coverage refusal) is tested here;
the scoring arithmetic is tested with SYNTHETIC weights that live only in this file and are labelled as such.
"""

import json
import math

import pytest
from hypothesis import example, given, settings
from hypothesis import strategies as st

SYNTH = "SYNTHETIC test weight, not a published value"


# --- the curated, quote-verified published facts ---------------------------------------------------------------------

def test_every_curated_claim_verifies_against_its_saved_excerpt(oram_verified):
    assert oram_verified["withheld"] == []


def test_published_values_match_the_pubmed_abstracts(oram, oram_verified):
    """Known answers from outside the repo. PubMed 26577414 (Oram 2016) and PubMed 27207547 (Patel 2016), abstracts retrieved
    2026-12-06: Oram 'AUC 0.88 [95% CI 0.87-0.89]' for T1D vs T2D with '30 T1D-associated risk variants';
    '>0.280 (>50th centile in those with T1D)'; '<0.234, <5th centile T1D'. Patel 'MODY (n = 805) and T1D (n = 1,963)
    (receiver operating characteristic area under the curve 0.87)'."""
    p = oram.published(oram_verified)
    assert p["n_variants"] == 30
    assert p["auc_t1d_vs_t2d"] == 0.88
    assert p["auc_mody_vs_t1d"] == 0.87
    assert (p["n_mody"], p["n_t1d"]) == (805, 1963)
    assert p["cutoff_t1d"] == 0.280 and p["cutoff_t2d"] == 0.234


def test_every_published_value_carries_its_quote_and_source_link(oram, oram_verified):
    for name, c in oram.published_claims(oram_verified).items():
        assert c["verified"] and c["quote"] and c["source"], name
        meta = oram_verified["sources"][c["source"]]
        assert meta["url"].startswith("https://") and meta["pmid"] and meta["licence"]


def test_a_tampered_quote_is_withheld_not_repaired(oram, sources):
    cur = sources.load_curation(oram.ORAM_CURATION)
    cur["auc"]["t1d_vs_t2d"]["quote"] = cur["auc"]["t1d_vs_t2d"]["quote"].replace("0.88", "0.98")
    v = sources.verify_curation(cur, sources.load_source_texts(cur))
    assert any(w["path"] == "auc.t1d_vs_t2d" for w in v["withheld"])
    assert oram.published(v)["auc_t1d_vs_t2d"] is None


# --- the weights are withheld, and nothing is substituted ------------------------------------------------------------

def test_shipped_curation_withholds_the_score_and_says_why(oram, oram_verified, ensembl):
    model = oram.build_model(oram_verified, ensembl)
    assert model.withheld_reason == "NO_WEIGHTS_CURATED"
    r = oram.score(model, {})
    assert r.status == "WITHHELD" and r.known is None and r.lo is None and r.hi is None
    assert "not open access" in oram.withheld_explanation(oram_verified, model).lower()


def test_the_access_evidence_is_recorded_with_its_date(oram_verified):
    acc = oram_verified["weights"]["access"]
    assert acc["retrieved"] == "2026-12-06"
    assert {a["pmcid"] for a in acc["sources"]} == {"PMC5642867", "PMC4920219"}
    assert all(a["open_access"] is False for a in acc["sources"])


def test_a_withheld_score_never_borrows_another_score(oram, oram_verified, ensembl, sources, verified):
    """The GRS2 (Sharp 2019) is a different 67-variant score; it must not be reported under the Oram name."""
    r = oram.score(oram.build_model(oram_verified, ensembl), {"rs9275490": 1})
    assert r.status == "WITHHELD" and r.observed == [] and r.detail.get("substituted") is None


def _verified_weights(n=30, bad_at=None, value=None):
    variants = []
    for i in range(n):
        v = {"rsid": f"rsS{i:02d}", "effect_allele": "A", "value": 0.1 + i / 100, "token": "x", "quote": SYNTH, "source": "s", "verified": True}
        variants.append(v)
    if bad_at is not None:
        variants[bad_at]["verified"] = False
        variants[bad_at]["value"] = None
    if value is not None:
        variants[0]["value"] = value
    return {"n_variants": {"value": 30, "verified": True}, "weights": {"variants": variants}}


def test_one_unverified_weight_withholds_the_whole_score(oram):
    assert oram.build_model(_verified_weights(bad_at=7), {}).withheld_reason == "WEIGHT_UNVERIFIED"


def test_a_wrong_number_of_weights_withholds_the_score(oram):
    assert oram.build_model(_verified_weights(n=29), {}).withheld_reason == "WEIGHT_COUNT_MISMATCH"


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -0.2, 0.0])
def test_a_non_finite_or_non_positive_weight_withholds_the_score(oram, bad):
    assert oram.build_model(_verified_weights(value=bad), {}).withheld_reason == "WEIGHT_UNVERIFIED"


# --- the ancestry gate -------------------------------------------------------------------------------------------------

def anc(ancestry, method="self_report", sp="EUR", posterior=None, confidence=None):
    return ancestry.AncestryCall(method, sp, posterior, confidence)


def test_european_ancestry_is_reported(gate, ancestry, oram_verified):
    v = gate.oram_verdict(oram_verified, anc(ancestry, sp="EUR"))
    assert (v["verdict"], v["reason_code"]) == ("REPORT", "VALIDATION_MATCH")


@pytest.mark.parametrize("sp", ["AFR", "AMR", "SAS", "EAS", "MID"])
def test_a_far_ancestry_abstains_and_states_the_european_limitation(gate, ancestry, oram_verified, sp):
    v = gate.oram_verdict(oram_verified, anc(ancestry, sp=sp))
    assert (v["verdict"], v["reason_code"]) == ("ABSTAIN", "FAR_FROM_VALIDATION")
    text = " ".join(v["trace"]).lower()
    assert "european" in text and "validated" in text


def test_unknown_or_uncertain_ancestry_abstains(gate, ancestry, oram_verified):
    assert gate.oram_verdict(oram_verified, ancestry.AncestryCall("unknown", None))["reason_code"] == "ANCESTRY_UNKNOWN"
    low = ancestry.AncestryCall("inferred", "EUR", {"EUR": 0.6, "AMR": 0.4}, "medium")
    assert gate.oram_verdict(oram_verified, low)["reason_code"] == "ANCESTRY_UNCERTAIN"


def test_a_withheld_european_statement_makes_even_european_ancestry_abstain(gate, ancestry, oram_verified):
    import copy
    v = copy.deepcopy(oram_verified)
    v["validation"]["european"]["verified"] = False
    assert gate.oram_verdict(v, anc(ancestry))["reason_code"] == "SOURCE_VALUE_WITHHELD"


# --- coverage and arithmetic, with SYNTHETIC weights ----------------------------------------------------------------

def synth_model(oram, n=30, scale_verified=False):
    vs = [oram.Variant(rsid=f"rsS{i:02d}", effect="A", weight=0.1 + i / 100, chrom="1", GRCh37=1000 + i, GRCh38=2000 + i, ref="G", alts=["A"]) for i in range(n)]
    return oram.OramModel(variants=vs, n_expected=n, withheld_reason=None, cutoffs={"t1d": 0.280, "t2d": 0.234}, scale_verified=scale_verified)


def dos(model, missing=(), d=1):
    return {v.rsid: (None if i in missing else d) for i, v in enumerate(model.variants)}


def test_full_coverage_score_is_the_weighted_sum(oram):
    m = synth_model(oram)
    r = oram.score(m, dos(m, d=2))
    assert r.status == "SCORED" and r.coverage == 1.0 and r.missing == []
    assert r.known == pytest.approx(sum(2 * v.weight for v in m.variants))
    assert r.lo == r.hi == r.known


def test_coverage_threshold_is_stated_and_is_exactly_90_percent(oram):
    assert oram.MIN_COVERAGE == 0.9
    m = synth_model(oram)
    assert oram.score(m, dos(m, missing=range(3))).status == "SCORED"            # 27/30 = 0.90
    refused = oram.score(m, dos(m, missing=range(4)))                            # 26/30
    assert refused.status == "REFUSED_COVERAGE" and refused.known is None
    assert refused.missing == [f"rsS{i:02d}" for i in range(4)]
    assert refused.reason == "COVERAGE_BELOW_THRESHOLD"


def test_missing_variants_widen_an_interval_that_always_contains_the_measured_part(oram):
    m = synth_model(oram)
    r = oram.score(m, dos(m, missing=(0, 1, 2)))
    miss = [v.weight for v in m.variants[:3]]
    assert r.known == pytest.approx(sum(v.weight for v in m.variants[3:]))
    assert r.lo == pytest.approx(r.known) and r.hi == pytest.approx(r.known + 2 * sum(miss))
    assert r.lo <= r.known <= r.hi and r.missing == ["rsS00", "rsS01", "rsS02"]


def test_no_observed_variant_is_never_a_score(oram):
    m = synth_model(oram)
    assert oram.score(m, {v.rsid: None for v in m.variants}).status == "REFUSED_COVERAGE"
    assert oram.score(m, {}).status == "REFUSED_COVERAGE"


def test_cutoff_bracket_is_off_unless_the_scale_is_verified(oram):
    m = synth_model(oram, scale_verified=False)
    assert oram.cutoff_bracket(m, 0.1, 0.1)["text"] is None
    assert "SCALE_NOT_VERIFIED" in oram.cutoff_bracket(m, 0.1, 0.1)["reason"]


@pytest.mark.parametrize("lo,hi,text", [
    (0.30, 0.31, "above the published T1D 50th-centile cut-off"),
    (0.10, 0.20, "below the published T1D 5th-centile cut-off"),
    (0.25, 0.26, "between the published T1D 5th-centile and 50th-centile cut-offs"),
    (0.20, 0.30, "interval spans a published cut-off: no band is stated"),
])
def test_cutoff_bracket_bands_once_the_scale_is_verified(oram, lo, hi, text):
    assert oram.cutoff_bracket(synth_model(oram, scale_verified=True), lo, hi)["text"] == text


@settings(deadline=None, max_examples=60)
@given(st.lists(st.integers(0, 2), min_size=30, max_size=30), st.randoms())
def test_property_the_score_does_not_depend_on_input_order(oram, doses, rnd):
    m = synth_model(oram)
    d = {v.rsid: x for v, x in zip(m.variants, doses)}
    items = list(d.items())
    rnd.shuffle(items)
    a, b = oram.score(m, d), oram.score(m, dict(items))
    assert a.known == pytest.approx(b.known)


@settings(deadline=None, max_examples=60)
@given(st.lists(st.integers(0, 2), min_size=30, max_size=30), st.integers(0, 29))
def test_property_more_risk_alleles_never_lower_the_score(oram, doses, i):
    m = synth_model(oram)
    base = {v.rsid: x for v, x in zip(m.variants, doses)}
    up = dict(base)
    up[m.variants[i].rsid] = min(2, base[m.variants[i].rsid] + 1)
    assert oram.score(m, up).known >= oram.score(m, base).known - 1e-12


@settings(deadline=None, max_examples=60)
@given(st.lists(st.booleans(), min_size=30, max_size=30))
@example([True] * 30)
@example([False] * 30)
def test_property_below_threshold_coverage_never_yields_a_score(oram, seen):
    m = synth_model(oram)
    d = {v.rsid: (1 if s else None) for v, s in zip(m.variants, seen)}
    r = oram.score(m, d)
    if sum(seen) / 30 < oram.MIN_COVERAGE:
        assert r.status == "REFUSED_COVERAGE" and r.known is None
    else:
        assert r.status == "SCORED" and r.lo <= r.known <= r.hi and math.isfinite(r.hi)


# --- a 23andMe array with variants missing: which ones are named, and the refusal ----------------------------------

def _array(tmp_path, present):
    lines = ["# SYNTHETIC test file", "# We are using reference human assembly build 37.", "# rsid\tchromosome\tposition\tgenotype"]
    lines += [f"rsS{i:02d}\t1\t{1000 + i}\tAA" for i in present]
    p = tmp_path / "a.txt"
    p.write_text("\n".join(lines) + "\n")
    return p


@pytest.mark.parametrize("n_present,status", [(30, "SCORED"), (27, "SCORED"), (26, "REFUSED_COVERAGE"), (10, "REFUSED_COVERAGE")])
def test_array_input_names_the_missing_variants_and_refuses_below_threshold(oram, genotype, tmp_path, n_present, status):
    m = synth_model(oram)
    parsed = genotype.parse_genotype_file(_array(tmp_path, range(n_present)))
    vc = genotype.call_panel(parsed, m.panel(), assume_reference_if_absent=parsed.kind == "vcf")
    r = oram.score(m, {k: c.dosage for k, c in vc.calls.items()})
    assert r.status == status
    assert r.missing == [f"rsS{i:02d}" for i in range(n_present, 30)]


# --- inside the pipeline ---------------------------------------------------------------------------------------------

def test_pipeline_reports_module_one_as_withheld_with_published_context(pipeline, clinical, tmp_path):
    from dbr_testkit import SKILL_DIR
    d = pipeline.run(SKILL_DIR / "examples" / "synthetic_t1d_high.vcf", tmp_path / "o", clinical=clinical.Clinical(), self_reported_ancestry="EUR", label="x")
    o = d["t1d_oram"]
    assert o["score"]["status"] == "WITHHELD" and o["score"]["known"] is None
    assert o["gate"]["verdict"] == "REPORT"
    assert o["published"]["auc_mody_vs_t1d"] == 0.87
    md = (tmp_path / "o" / "report.md").read_text()
    assert "Oram" in md and "WITHHELD" in md and "not open access" in md.lower()
    assert json.loads((tmp_path / "o" / "result.json").read_text())["data"]["t1d_oram"]["score"]["status"] == "WITHHELD"


def test_pipeline_abstains_the_gate_for_a_non_european_person(pipeline, clinical, tmp_path):
    from dbr_testkit import SKILL_DIR
    d = pipeline.run(SKILL_DIR / "examples" / "synthetic_t1d_high.vcf", tmp_path / "o", clinical=clinical.Clinical(), self_reported_ancestry="AFR", label="x")
    assert d["t1d_oram"]["gate"]["verdict"] == "ABSTAIN"
    assert "validated" in (tmp_path / "o" / "report.md").read_text().lower()

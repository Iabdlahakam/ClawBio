"""Per-person estimates. Every expected number below is worked out by hand from a quoted effect size:

  rs10305420 T allele : 0.76 kg additional loss per allele, 95% CI 0.34 to 1.27 kg  (Nature 2026: "additional 0.76 kg weight
                        loss per allele (95% CI, [-1.27, -0.34] kg)")
  rs6923761  A allele : 0.08 % HbA1c smaller reduction per allele, 95% CI 0.04 to 0.12  (Dawed 2023 abstract)
  rs140226575 A allele: 0.25 % HbA1c greater reduction per allele, SE 0.06, NO CI printed

So a TT genotype is 2 x (-0.76) = -1.52 kg with interval 2 x (-1.27) = -2.54 to 2 x (-0.34) = -0.68. None of these is
computed by the code under test.
"""

import pytest
from hypothesis import HealthCheck, given, settings, strategies as st

# `mk` is a stateless factory, so reusing it across generated examples is safe.
def stateless(n):
    return settings(deadline=None, max_examples=n, suppress_health_check=[HealthCheck.function_scoped_fixture])

ALL = ["rs10305420", "rs1800437", "rs11760106", "rs9357296", "rs6923761", "rs140226575"]


@pytest.fixture
def mk(genotype, ancestry, estimate):
    def make(dosages=None, *, eur=True, anc=None, **person):
        d = {r: 0 for r in ALL}
        d.update(dosages or {})
        calls = {r: genotype.VariantCall("ok", v, alleles=()) for r, v in d.items()}
        p = dict(age=52, sex="F", bmi=35.1, diabetes=True, drug="tirzepatide")
        p.update(person)
        a = anc or ancestry.AncestryCall(method="self_report", superpop="EUR" if eur else "AFR")
        return calls, estimate.Person(**p), a
    return make


def run(estimate, verified, mk, dosages=None, **kw):
    calls, person, anc = mk(dosages, **{k: v for k, v in kw.items() if k in ("eur", "anc", "age", "sex", "bmi", "diabetes", "drug")})
    extra = {k: v for k, v in kw.items() if k in ("ld_provider", "min_proxy_r2", "typed_alleles")}
    return estimate.estimate_all(verified, calls, person, anc, **extra)["outcomes"]


# --- known answers -------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("dose,point,lo,hi", [
    (0, 0.0, 0.0, 0.0),
    (1, -0.76, -1.27, -0.34),
    (2, -1.52, -2.54, -0.68),
])
def test_weight_known_answer(estimate, verified, mk, dose, point, lo, hi):
    o = run(estimate, verified, mk, {"rs10305420": dose})["weight"]
    e = o["estimate"]
    assert o["verdict"] == "REPORT"
    assert (e["point"], e["lo"], e["hi"]) == pytest.approx((point, lo, hi))
    assert e["unit"] == "kg" and e["baseline"] is (dose == 0)


@pytest.mark.parametrize("dose,point,lo,hi", [
    (1, 0.08, 0.04, 0.12),
    (2, 0.16, 0.08, 0.24),
])
def test_hba1c_known_answer(estimate, verified, mk, dose, point, lo, hi):
    o = run(estimate, verified, mk, {"rs6923761": dose})["hba1c"]
    assert o["verdict"] == "REPORT"
    assert (o["estimate"]["point"], o["estimate"]["lo"], o["estimate"]["hi"]) == pytest.approx((point, lo, hi))


def test_hba1c_with_the_arrb1_allele_has_no_ci_so_no_interval_and_no_number(estimate, verified, mk):
    o = run(estimate, verified, mk, {"rs6923761": 1, "rs140226575": 1})["hba1c"]
    assert o["verdict"] == "RAW_ONLY" and "NO_PUBLISHED_CI" in o["reason_codes"]
    assert o["estimate"] is None


def test_side_effects_with_a_risk_allele_are_raw_only_because_the_text_prints_no_ci(estimate, verified, mk):
    out = run(estimate, verified, mk, {"rs11760106": 2, "rs9357296": 1})
    for k in ("vomiting", "nausea"):
        assert out[k]["verdict"] == "RAW_ONLY" and "NO_PUBLISHED_CI" in out[k]["reason_codes"]
        assert out[k]["estimate"] is None


def test_the_odds_ratio_algebra_is_ready_for_when_a_ci_is_published(estimate):
    """Hypothetical effect (not in the curation): OR 2.0, CI 1.5-3.0. Two alleles: OR^2 = 4.0, CI 2.25-9.0."""
    v = {"rsid": "rsT", "effect": {"type": "odds_ratio", "value": 2.0, "ci_low": 1.5, "ci_high": 3.0}}
    out = estimate.combine_effects([(v["effect"], 2)])
    assert (out["point"], out["lo"], out["hi"]) == pytest.approx((4.0, 2.25, 9.0))


def test_two_independent_effects_combine_in_quadrature(estimate):
    """Hand-worked: -1.0 (-2.0,-0.5) + -2.0 (-3.0,-1.5). Down: sqrt(1^2+1^2); up: sqrt(0.5^2+0.5^2)."""
    a = {"type": "beta", "value": -1.0, "ci_low": -2.0, "ci_high": -0.5}
    b = {"type": "beta", "value": -2.0, "ci_low": -3.0, "ci_high": -1.5}
    out = estimate.combine_effects([(a, 1), (b, 1)])
    assert out["point"] == pytest.approx(-3.0)
    assert out["lo"] == pytest.approx(-3.0 - 2 ** 0.5)
    assert out["hi"] == pytest.approx(-3.0 + 0.5 * 2 ** 0.5)


# --- negative controls ---------------------------------------------------------------------------------------------

def test_a_genome_with_no_effect_alleles_returns_the_baseline_not_a_signal(estimate, verified, mk):
    out = run(estimate, verified, mk, {})
    for k, base in (("weight", 0.0), ("hba1c", 0.0), ("nausea", 1.0), ("vomiting", 1.0)):
        o = out[k]
        assert o["verdict"] == "REPORT", k
        assert o["estimate"]["baseline"] is True
        assert (o["estimate"]["point"], o["estimate"]["lo"], o["estimate"]["hi"]) == (base, base, base)


def test_far_ancestry_returns_no_number(estimate, verified, mk):
    out = run(estimate, verified, mk, {"rs10305420": 2, "rs6923761": 2}, eur=False)       # AFR
    assert all(o["estimate"] is None for o in out.values() if o["verdict"] != "NOT_APPLICABLE")
    assert out["hba1c"]["verdict"] == "ABSTAIN" and "FAR_FROM_DISCOVERY" in out["hba1c"]["reason_codes"]
    assert out["nausea"]["verdict"] == "ABSTAIN" and out["vomiting"]["verdict"] == "ABSTAIN"
    assert out["weight"]["verdict"] == "RAW_ONLY" and "DIRECTIONAL_ONLY" in out["weight"]["reason_codes"]


def test_unknown_ancestry_abstains_everywhere(estimate, verified, mk, ancestry):
    out = run(estimate, verified, mk, {"rs10305420": 2}, anc=ancestry.AncestryCall(method="unknown", superpop=None))
    assert {o["verdict"] for o in out.values()} == {"ABSTAIN"}
    assert all("ANCESTRY_UNKNOWN" in o["reason_codes"] for o in out.values())


# --- applicability -------------------------------------------------------------------------------------------------

def test_hba1c_is_not_applicable_without_diabetes(estimate, verified, mk):
    for status in (False, None):
        o = run(estimate, verified, mk, {"rs6923761": 2}, diabetes=status)["hba1c"]
        assert o["verdict"] == "NOT_APPLICABLE" and o["estimate"] is None
    assert "NOT_DIABETIC" in run(estimate, verified, mk, {}, diabetes=False)["hba1c"]["reason_codes"]
    assert "DIABETES_STATUS_UNKNOWN" in run(estimate, verified, mk, {}, diabetes=None)["hba1c"]["reason_codes"]


def test_the_tirzepatide_only_variant_is_left_out_for_semaglutide(estimate, verified, mk):
    o = run(estimate, verified, mk, {"rs1800437": 2}, drug="semaglutide")["vomiting"]
    rs = [c["rsid"] for c in o["contributors"]]
    assert "rs1800437" not in rs and "rs11760106" in rs
    assert o["verdict"] == "REPORT" and o["estimate"]["baseline"] is True      # rs11760106 dosage 0 -> baseline


def test_unspecified_drug_stops_a_tirzepatide_only_variant_from_being_quantified(estimate, verified, mk):
    o = run(estimate, verified, mk, {}, drug=None)["vomiting"]
    assert o["verdict"] == "RAW_ONLY" and "DRUG_NOT_SPECIFIED" in o["reason_codes"]


# --- missing and refused variants ----------------------------------------------------------------------------------

def test_a_missing_variant_is_never_imputed_as_zero(genotype, estimate, verified, mk):
    calls, person, anc = mk({"rs10305420": 0})
    calls["rs10305420"] = genotype.VariantCall("not_on_array", None, alleles=())
    o = estimate.estimate_all(verified, calls, person, anc)["outcomes"]["weight"]
    assert o["estimate"] is None and o["verdict"] == "ABSTAIN" and "MISSING_VARIANT" in o["reason_codes"]
    assert o["contributors"][0]["dosage"] is None


@pytest.mark.parametrize("status,code", [("ambiguous_strand", "STRAND_AMBIGUOUS"), ("allele_mismatch", "ALLELE_MISMATCH"),
                                         ("coordinate_mismatch", "COORDINATE_MISMATCH")])
def test_refused_calls_carry_their_own_reason(genotype, estimate, verified, mk, status, code):
    calls, person, anc = mk({})
    calls["rs10305420"] = genotype.VariantCall(status, None, alleles=())
    o = estimate.estimate_all(verified, calls, person, anc)["outcomes"]["weight"]
    assert o["estimate"] is None and code in o["reason_codes"]


def test_a_withheld_source_value_blocks_the_variant(genotype, sources, estimate, mk):
    cur = sources.load_curation()
    texts = sources.load_source_texts(cur)
    for v in cur["variants"]:
        if v["rsid"] == "rs10305420":
            v["effect"]["value"]["quote"] = "an additional 0.75 kg weight loss per allele"
    bad = sources.finalise(sources.verify_curation(cur, texts))
    calls, person, anc = mk({"rs10305420": 2})
    o = estimate.estimate_all(bad, calls, person, anc)["outcomes"]["weight"]
    assert o["estimate"] is None and "SOURCE_VALUE_WITHHELD" in o["reason_codes"] and o["verdict"] == "ABSTAIN"


# --- grade and context ---------------------------------------------------------------------------------------------

def test_outcome_grade_is_the_weakest_contributing_grade(estimate, verified, mk):
    out = run(estimate, verified, mk, {})
    assert out["weight"]["grade"] == "CONFLICTING"
    assert out["hba1c"]["grade"] == "SINGLE_STUDY"          # rs6923761 and rs140226575 are both single-study
    assert out["nausea"]["grade"] == "GWAS_SIGNIFICANT"


def test_clinical_context_sits_beside_the_estimate_and_is_stated_to_be_larger(estimate, verified, mk):
    calls, person, anc = mk({"rs10305420": 1}, age=61, sex="M", bmi=33.0, diabetes=True, drug="semaglutide")
    res = estimate.estimate_all(verified, calls, person, anc)
    ctx = res["clinical_context"]
    assert ctx["inputs"] == {"age": 61, "sex": "M", "bmi": 33.0, "diabetes": True, "drug": "semaglutide"}
    assert "larger" in ctx["statement"].lower() and "genetic" in ctx["statement"].lower()
    factors = {f["factor"] for f in ctx["quoted_predictors"]}
    assert {"age", "sex", "drug", "t2d"} <= factors
    assert all(f["quote"] for f in ctx["quoted_predictors"])


def test_missing_clinical_inputs_are_stated_not_assumed(estimate, verified, mk):
    calls, person, anc = mk({}, age=None, sex=None, bmi=None, diabetes=None, drug=None)
    ctx = estimate.estimate_all(verified, calls, person, anc)["clinical_context"]
    assert set(ctx["missing"]) == {"age", "sex", "bmi", "diabetes", "drug"}


def test_no_output_is_a_treatment_recommendation(estimate, verified, mk):
    import json
    res = json.dumps(estimate.estimate_all(verified, *mk({"rs10305420": 2, "rs6923761": 1}))).lower()
    for phrase in ("you should", "we recommend", "should take", "should start", "switch to", "prescribe", "dose of"):
        assert phrase not in res


# --- properties ----------------------------------------------------------------------------------------------------

@stateless(60)
@given(st.fixed_dictionaries({r: st.integers(0, 2) for r in ALL}), st.sampled_from(["semaglutide", "tirzepatide", None]),
       st.sampled_from([True, False, None]))
def test_numbers_are_only_ever_intervals_and_never_without_a_ci(estimate, verified, mk, d, drug, diab):
    out = run(estimate, verified, mk, d, drug=drug, diabetes=diab)
    for kind, o in out.items():
        e = o["estimate"]
        if e is None:
            assert o["verdict"] in ("RAW_ONLY", "ABSTAIN", "NOT_APPLICABLE")
            continue
        assert o["verdict"] == "REPORT"
        assert e["lo"] <= e["point"] <= e["hi"]
        for c in o["contributors"]:
            if c["dosage"]:                                  # a carrier must rest on a published CI
                assert c["has_published_ci"] is True


@stateless(40)
@given(st.integers(0, 1))
def test_more_t_alleles_never_means_less_weight_loss(estimate, verified, mk, d):
    a = run(estimate, verified, mk, {"rs10305420": d})["weight"]["estimate"]["point"]
    b = run(estimate, verified, mk, {"rs10305420": d + 1})["weight"]["estimate"]["point"]
    assert b <= a


@given(st.permutations(ALL))
def test_result_does_not_depend_on_variant_order(genotype, estimate, verified, ancestry, order):
    p = estimate.Person(age=40, sex="F", bmi=30.0, diabetes=True, drug="tirzepatide")
    d = {"rs10305420": 1, "rs6923761": 2, "rs1800437": 0, "rs11760106": 0, "rs9357296": 0, "rs140226575": 0}
    calls = {r: genotype.VariantCall("ok", d[r], alleles=()) for r in order}
    anc = ancestry.AncestryCall(method="self_report", superpop="EUR")
    ref = {r: genotype.VariantCall("ok", d[r], alleles=()) for r in ALL}
    assert estimate.estimate_all(verified, calls, p, anc) == estimate.estimate_all(verified, ref, p, anc)


# --- proxies -------------------------------------------------------------------------------------------------------

class FakeLD:
    """SYNTHETIC LD provider for tests: tag rs9357296 carries the T-allele haplotype of rs10305420 via its G allele."""

    def __init__(self, ld, r2, orientation="G"):
        self.proxy = ld.Proxy(tag_rsid="rs9357296", tag_ref="A", tag_alt="G", r2=r2, population="SYNTHETIC",
                              effect_allele_on_tag=orientation, source="test")

    def find_proxies(self, target, is_typed):
        return [self.proxy] if target == "rs10305420" and is_typed("rs9357296") else []


def with_missing_target(genotype, mk):
    calls, person, anc = mk({})
    calls["rs10305420"] = genotype.VariantCall("not_on_array", None, alleles=())
    return calls, person, anc


def test_accepted_proxy_gives_a_proxy_based_estimate_with_a_widened_interval(genotype, ld, estimate, verified, mk):
    """Tag GG -> dosage 2. Proxy interval allows the true dosage to be 1 or 2 (not 0: the call is two copies):
    point 2 x -0.76 = -1.52; lower = min(1,2) x -1.27 = -2.54; upper = max(1,2) x -0.34 -> -0.34."""
    calls, person, anc = with_missing_target(genotype, mk)
    res = estimate.estimate_all(verified, calls, person, anc, ld_provider=FakeLD(ld, 0.9), min_proxy_r2=0.8,
                                typed_alleles=lambda r: ("G", "G") if r == "rs9357296" else None)
    o = res["outcomes"]["weight"]
    e = o["estimate"]
    assert o["verdict"] == "REPORT" and e["proxy_based"] is True
    assert (e["point"], e["lo"], e["hi"]) == pytest.approx((-1.52, -2.54, -0.34))
    c = o["contributors"][0]
    assert c["proxy"]["tag_rsid"] == "rs9357296" and c["proxy"]["r2"] == 0.9 and c["proxy"]["used"] is True


def test_proxy_below_the_r2_floor_is_reported_but_not_used(genotype, ld, estimate, verified, mk):
    calls, person, anc = with_missing_target(genotype, mk)
    res = estimate.estimate_all(verified, calls, person, anc, ld_provider=FakeLD(ld, 0.75), min_proxy_r2=0.8,
                                typed_alleles=lambda r: ("G", "G"))
    o = res["outcomes"]["weight"]
    assert o["estimate"] is None and "MISSING_VARIANT" in o["reason_codes"]
    p = o["contributors"][0]["proxy_candidates"][0]
    assert (p["tag_rsid"], p["r2"], p["used"], p["rejected_because"]) == ("rs9357296", 0.75, False, "r2_below_threshold")


def test_proxy_without_orientation_is_reported_but_never_guessed(genotype, ld, estimate, verified, mk):
    calls, person, anc = with_missing_target(genotype, mk)
    res = estimate.estimate_all(verified, calls, person, anc, ld_provider=FakeLD(ld, 0.99, orientation=None),
                                typed_alleles=lambda r: ("G", "G"))
    o = res["outcomes"]["weight"]
    assert o["estimate"] is None
    assert o["contributors"][0]["proxy_candidates"][0]["rejected_because"] == "orientation_unknown"


# --- review findings: wording, class-level drug evidence, rule trace -----------------------------------------------

def test_class_level_drug_evidence_is_flagged_for_hba1c(estimate, verified, mk):
    o = run(estimate, verified, mk, {"rs6923761": 1})["hba1c"]
    assert any("class" in n.lower() and "tirzepatide" in n for n in o["notes"]), o["notes"]


def test_each_contributor_carries_its_gate_rule_trace(estimate, verified, mk):
    o = run(estimate, verified, mk, {})["weight"]
    assert o["contributors"][0]["transfer_trace"] and all(isinstance(t, str) for t in o["contributors"][0]["transfer_trace"])


def test_the_discovery_wording_covers_self_reported_ancestry_too(gate):
    assert "self-reported" in gate.REASONS["DISCOVERY_MATCH"].lower()

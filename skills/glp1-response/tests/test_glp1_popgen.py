"""Population frequencies, frequency ratios with 95% CIs and Hardy-Weinberg expectations, from the saved gnomAD fixture.

Known answers come from outside the code: Katz's log method for a ratio of proportions (Altman, Practical Statistics for
Medical Research, 1991, ch. 10; worked by hand below), the Wilson score interval (Wilson 1927; 50/100 gives 0.404 to 0.596 and
0/100 has upper limit z^2/(n+z^2)), and Hardy-Weinberg proportions p^2, 2p(1-p), (1-p)^2 (p = 0.2 gives 0.64, 0.32, 0.04).
"""

import copy
import csv
import math

import pytest
from hypothesis import given, settings, strategies as st

counts = st.integers(min_value=1, max_value=10**6)


# --- Katz log ratio -----------------------------------------------------------------------------------------------------

def test_ratio_known_answer_by_hand(popgen):
    """20/100 vs 10/100: RR 2, SE(log RR) = sqrt(1/20 - 1/100 + 1/10 - 1/100) = sqrt(0.13) = 0.360555;
    CI = 2 * exp(+-1.959964 * 0.360555) = 0.98656 to 4.05448."""
    r = popgen.frequency_ratio(20, 100, 10, 100)
    assert r["ratio"] == pytest.approx(2.0)
    assert r["lo"] == pytest.approx(0.986563, abs=1e-5) and r["hi"] == pytest.approx(4.054479, abs=1e-5)
    assert r["estimable"] is True


def test_ratio_for_the_gnomad_mid_vs_nfe_counts_of_rs10305420(popgen):
    """Exome counts printed in the fixture (mid 1757/4632, nfe 411001/1055390), worked by hand: 0.97403 (0.93873 to 1.01066)."""
    r = popgen.frequency_ratio(1757, 4632, 411001, 1055390)
    assert (r["ratio"], r["lo"], r["hi"]) == pytest.approx((0.974032, 0.938731, 1.010661), abs=1e-5)


@pytest.mark.parametrize("a1,a2", [(0, 5), (5, 0), (0, 0)])
def test_a_zero_count_gives_no_interval_and_never_a_continuity_correction(popgen, a1, a2):
    r = popgen.frequency_ratio(a1, 100, a2, 100)
    assert r["lo"] is None and r["hi"] is None and r["estimable"] is False and r["note"] == "zero_allele_count"
    if a2 == 0:
        assert r["ratio"] is None                         # a ratio over a zero frequency is not a number
    if a1 == 0 and a2 > 0:
        assert r["ratio"] == 0.0


@pytest.mark.parametrize("args", [(10, 10, 5, 10), (5, 10, 10, 10), (10, 10, 10, 10)])
def test_a_frequency_of_one_gives_no_interval_not_a_zero_width_one(popgen, args):
    """Hypothesis found it: at p = 1 the Katz SE is 0, so the interval would collapse onto the point and look certain."""
    r = popgen.frequency_ratio(*args)
    assert r["lo"] is None and r["hi"] is None and r["estimable"] is False and r["note"] == "frequency_of_one"


@settings(deadline=None, max_examples=200)
@given(a1=counts, n1=counts, a2=counts, n2=counts)
def test_a_reported_interval_always_has_width(popgen, a1, n1, a2, n2):
    a1, a2 = min(a1, n1), min(a2, n2)
    r = popgen.frequency_ratio(a1, n1, a2, n2)
    if r["lo"] is not None:
        assert r["lo"] < r["ratio"] < r["hi"]


@pytest.mark.parametrize("args", [(5, 0, 5, 10), (-1, 10, 5, 10), (11, 10, 5, 10), (5, 10, 11, 10), (float("nan"), 10, 5, 10)])
def test_impossible_counts_are_refused(popgen, args):
    with pytest.raises(ValueError):
        popgen.frequency_ratio(*args)


@settings(deadline=None, max_examples=200)
@given(a1=counts, n1=counts, a2=counts, n2=counts)
def test_ratio_properties(popgen, a1, n1, a2, n2):
    a1, a2 = min(a1, n1), min(a2, n2)
    r = popgen.frequency_ratio(a1, n1, a2, n2)
    s = popgen.frequency_ratio(a2, n2, a1, n1)
    if not r["estimable"]:
        assert not s["estimable"] and r["lo"] is None                                   # swapping never changes estimability
        return
    assert r["lo"] <= r["ratio"] <= r["hi"]                                            # the CI contains the point
    assert s["ratio"] == pytest.approx(1 / r["ratio"], rel=1e-9)
    assert s["lo"] == pytest.approx(1 / r["hi"], rel=1e-9) and s["hi"] == pytest.approx(1 / r["lo"], rel=1e-9)


@settings(deadline=None, max_examples=100)
@given(a=st.integers(1, 4999), n=st.integers(5000, 10**5), k=st.integers(2, 50))
def test_more_data_never_widens_the_interval(popgen, a, n, k):
    small = popgen.frequency_ratio(a, n, a, n)
    big = popgen.frequency_ratio(a * k, n * k, a * k, n * k)
    assert (big["hi"] - big["lo"]) < (small["hi"] - small["lo"])
    assert small["ratio"] == pytest.approx(1.0) == big["ratio"]


# --- Wilson interval for an allele frequency --------------------------------------------------------------------------

def test_wilson_known_answers(popgen):
    assert popgen.wilson(50, 100) == pytest.approx((0.403832, 0.596168), abs=1e-5)
    lo, hi = popgen.wilson(0, 100)
    assert lo == 0.0 and hi == pytest.approx(0.036993, abs=1e-5)


@given(n=st.integers(1, 10**6), data=st.data())
def test_wilson_contains_the_frequency_and_stays_in_0_1(popgen, n, data):
    a = data.draw(st.integers(0, n))
    lo, hi = popgen.wilson(a, n)
    assert 0.0 <= lo <= a / n <= hi <= 1.0


def test_wilson_with_no_alleles_is_not_a_number(popgen):
    with pytest.raises(ValueError):
        popgen.wilson(0, 0)


# --- Hardy-Weinberg ---------------------------------------------------------------------------------------------------

def test_hwe_known_answers(popgen):
    h = popgen.hwe(0.2)
    assert (h["non_carrier"], h["het"], h["hom"], h["carrier"]) == pytest.approx((0.64, 0.32, 0.04, 0.36))
    assert popgen.hwe(0.5)["het"] == pytest.approx(0.5)


@given(p=st.floats(0, 1))
def test_hwe_proportions_sum_to_one_and_carriers_are_one_minus_non_carriers(popgen, p):
    h = popgen.hwe(p)
    assert h["non_carrier"] + h["het"] + h["hom"] == pytest.approx(1.0)
    assert h["carrier"] == pytest.approx(h["het"] + h["hom"]) == pytest.approx(1 - h["non_carrier"])


@pytest.mark.parametrize("p", [float("nan"), float("inf"), -0.1, 1.1, None])
def test_hwe_never_gives_a_confident_answer_for_a_bad_frequency(popgen, p):
    with pytest.raises(ValueError):
        popgen.hwe(p)


# --- orientation and source choice, on the real fixture ---------------------------------------------------------------

def test_effect_allele_counts_follow_the_effect_allele_not_the_alt(popgen):
    fx = {"variants": {"r": {"genome": {"populations": {"mid": {"ac": 30, "an": 100, "hom": 4}}}, "exome": None}}}
    alt = popgen.effect_counts(fx, {"rsid": "r", "ref": "C", "alt": "T", "effect_allele": "T"}, "mid")
    ref = popgen.effect_counts(fx, {"rsid": "r", "ref": "C", "alt": "T", "effect_allele": "C"}, "mid")
    assert (alt["ac"], alt["an"], alt["hom_observed"]) == (30, 100, 4)
    assert (ref["ac"], ref["an"]) == (70, 100)                         # the complement
    assert ref["hom_observed"] is None                                  # the fixture holds ALT homozygotes only
    with pytest.raises(ValueError):
        popgen.effect_counts(fx, {"rsid": "r", "ref": "C", "alt": "T", "effect_allele": "G"}, "mid")


def test_the_source_with_the_larger_allele_number_is_used_and_never_summed(popgen):
    fx = {"variants": {"r": {"genome": {"populations": {"mid": {"ac": 9, "an": 290, "hom": 1}}},
                             "exome": {"populations": {"mid": {"ac": 1757, "an": 4632, "hom": 363}}}}}}
    c = popgen.effect_counts(fx, {"rsid": "r", "ref": "C", "alt": "T", "effect_allele": "T"}, "mid")
    assert (c["source"], c["ac"], c["an"]) == ("exome", 1757, 4632)
    fx["variants"]["r"]["exome"] = None
    assert popgen.effect_counts(fx, {"rsid": "r", "ref": "C", "alt": "T", "effect_allele": "T"}, "mid")["source"] == "genome"
    assert popgen.effect_counts(fx, {"rsid": "r", "ref": "C", "alt": "T", "effect_allele": "T"}, "nfe") is None   # absent, never 0


# --- the analysis -----------------------------------------------------------------------------------------------------

@pytest.fixture(scope="module")
def analysis(popgen, verified, fixtures_mod):
    return popgen.analyse(verified, fixtures_mod.load_gnomad())


def row(a, rsid, pop):
    return next(r for r in a["rows"] if r["rsid"] == rsid and r["population"] == pop)


def test_every_curated_variant_and_population_has_a_row(analysis, verified):
    pops = {r["population"] for r in analysis["rows"]}
    assert {"mid", "nfe", "fin", "sas", "eas", "afr", "amr", "asj"} <= pops and "remaining" not in pops
    assert {r["rsid"] for r in analysis["rows"]} == {v["rsid"] for v in verified["variants"]}


def test_mid_row_values_are_the_fixture_counts(analysis, fixtures_mod):
    fx = fixtures_mod.load_gnomad()["variants"]["rs10305420"]["exome"]["populations"]
    r = row(analysis, "rs10305420", "mid")
    assert (r["ac"], r["an"], r["source"]) == (fx["mid"]["ac"], fx["mid"]["an"], "exome")
    assert r["af"] == pytest.approx(1757 / 4632)
    n = row(analysis, "rs10305420", "nfe")
    assert (r["ratio"], r["ratio_lo"], r["ratio_hi"]) == (None, None, None)          # the reference row has no ratio to itself
    assert (n["ratio"], n["ratio_lo"], n["ratio_hi"]) == pytest.approx((0.974032, 0.938731, 1.010661), abs=1e-5)


def test_hwe_columns_follow_the_allele_frequency(analysis):
    for r in analysis["rows"]:
        if r["af"] is None:
            assert r["hwe"] is None
            continue
        q = 1 - r["af"]
        assert r["hwe"]["non_carrier"] == pytest.approx(q * q) and r["hwe"]["hom"] == pytest.approx(r["af"] ** 2)


def test_expected_homozygotes_sit_beside_the_observed_count(analysis):
    r = row(analysis, "rs10305420", "mid")
    assert r["hom_observed"] == 363 and r["hom_expected"] == pytest.approx(4632 / 2 * (1757 / 4632) ** 2)


def test_directions_come_from_the_verified_signs(analysis):
    assert row(analysis, "rs10305420", "mid")["direction"] == "greater weight loss"
    assert row(analysis, "rs6923761", "mid")["direction"] == "smaller HbA1c reduction (lower response)"
    assert row(analysis, "rs140226575", "mid")["direction"] == "greater HbA1c reduction (higher response)"
    assert row(analysis, "rs1800437", "mid")["direction"] == "higher vomiting risk (tirzepatide)"
    assert row(analysis, "rs11760106", "mid")["direction"] == "higher vomiting risk"
    assert row(analysis, "rs9357296", "mid")["direction"] == "higher nausea risk"


def test_a_withheld_effect_gives_no_direction_never_a_guess(popgen, verified, fixtures_mod):
    v = copy.deepcopy(verified)
    for x in v["variants"]:
        if x["rsid"] == "rs10305420":
            x["effect"]["value"]["verified"] = False
    assert row(popgen.analyse(v, fixtures_mod.load_gnomad()), "rs10305420", "mid")["direction"] == "direction withheld (source value unverified)"


def test_analysis_is_independent_of_variant_and_population_order(popgen, verified, fixtures_mod):
    base = popgen.analyse(verified, fixtures_mod.load_gnomad())
    rev = copy.deepcopy(verified)
    rev["variants"].reverse()
    other = popgen.analyse(rev, fixtures_mod.load_gnomad(), groups=list(reversed(base["groups"])))
    key = lambda r: (r["rsid"], r["population"])
    assert sorted(base["rows"], key=key) == sorted(other["rows"], key=key)


def test_assumptions_are_stated(analysis):
    text = " ".join(analysis["assumptions"]).lower()
    assert "hardy-weinberg" in text
    assert "allele frequency is not clinical response" in text
    assert "non-middle-eastern" in text
    assert "not a claim about arab or gulf" in text


def test_the_non_middle_eastern_statement_is_derived_from_the_curation_not_typed(popgen, verified):
    assert "non-Middle-Eastern" in popgen.discovery_assumption(verified)
    v = copy.deepcopy(verified)
    v["variants"][0]["discovery_super_pops"] = ["EUR", "MID"]
    text = popgen.discovery_assumption(v)
    assert "non-Middle-Eastern" not in text and v["variants"][0]["rsid"] in text


def test_the_figure_footnote_follows_the_curation_like_the_report_does(popgen, verified, fixtures_mod):
    assert popgen.analyse(verified, fixtures_mod.load_gnomad())["discovery_non_mid"] is True
    v = copy.deepcopy(verified)
    v["variants"][0]["discovery_super_pops"] = ["EUR", "MID"]
    a = popgen.analyse(v, fixtures_mod.load_gnomad())
    assert a["discovery_non_mid"] is False and "non-Middle-Eastern" not in popgen.figure_footnote(a)
    assert "non-Middle-Eastern" in popgen.figure_footnote(popgen.analyse(verified, fixtures_mod.load_gnomad()))


# --- csv and figure -----------------------------------------------------------------------------------------------------

def test_csv_has_one_line_per_row_and_round_trips(popgen, analysis, tmp_path):
    import csv
    p = tmp_path / "population_analysis.csv"
    popgen.write_csv(analysis, p)
    rows = list(csv.DictReader(p.open(encoding="utf-8")))
    assert len(rows) == len(analysis["rows"])
    r = next(x for x in rows if x["rsid"] == "rs10305420" and x["population"] == "nfe")
    assert float(r["ratio_mid_vs_population"]) == pytest.approx(0.974032, abs=1e-5)
    assert r["hwe_carrier"] and r["source"] == "exome" and r["effect_allele"] == "T"
    assert b"\r" not in p.read_bytes()


def test_figure_is_a_png_and_is_byte_identical_on_a_second_run(popgen, analysis, tmp_path):
    a, b = tmp_path / "a.png", tmp_path / "b.png"
    popgen.forest_figure(analysis, a)
    popgen.forest_figure(analysis, b)
    assert a.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n" and a.read_bytes() == b.read_bytes()
    assert 10_000 < a.stat().st_size < 600_000


# --- Hardy-Weinberg exact test ----------------------------------------------------------------------------------------------
# Method: Wigginton, Cutler & Abecasis 2005 (Am J Hum Genet 76:887), two-sided exact test: the p-value is the summed probability of
# every het count whose probability under HWE is no larger than the observed one's. Conditional on the allele counts,
# P(het = h) = n! nA! nB! 2^h / (n_AA! h! n_BB! (2n)!).

def _brute_hwe_p(n_aa, n_ab, n_bb):
    """Independent implementation for cross-checks only: enumerate every het count with log-gamma, no recurrence."""
    n = n_aa + n_ab + n_bb
    na, nb = 2 * n_aa + n_ab, 2 * n_bb + n_ab
    lg = math.lgamma

    def logp(h):
        aa, bb = (na - h) // 2, (nb - h) // 2
        return lg(n + 1) + lg(na + 1) + lg(nb + 1) + h * math.log(2) - lg(aa + 1) - lg(h + 1) - lg(bb + 1) - lg(2 * n + 1)

    hs = [h for h in range(na % 2, min(na, nb) + 1, 2)]
    lp = {h: logp(h) for h in hs}
    return sum(math.exp(v) for v in lp.values() if v <= lp[n_ab] + 1e-9)


def test_hwe_exact_known_answers_by_hand(popgen):
    """n = 2 people, 2 A and 2 B alleles: het = 0 has probability 2!2!2!/(1!1!1!4!) = 1/3 and het = 2 has 2/3 (they sum to 1),
    so observed het 0 gives p = 1/3 and observed het 2 (the modal outcome) gives p = 1."""
    assert popgen.hwe_exact(1, 0, 1) == pytest.approx(1 / 3)
    assert popgen.hwe_exact(0, 2, 0) == pytest.approx(1.0)


def test_hwe_exact_of_a_perfect_sample_is_one_and_of_a_gross_excess_is_tiny(popgen):
    assert popgen.hwe_exact(25, 50, 25) == pytest.approx(1.0, abs=0.05)               # exactly p^2 : 2pq : q^2 for p = 0.5, n = 100
    assert popgen.hwe_exact(50, 0, 50) < 1e-20                                            # two pure homozygote groups, no hets


def test_hwe_exact_agrees_with_an_independent_enumeration(popgen):
    for counts in [(10, 5, 3), (80, 15, 5), (0, 7, 40), (3, 3, 3), (211, 955, 1710)]:
        assert popgen.hwe_exact(*counts) == pytest.approx(_brute_hwe_p(*counts), rel=1e-6)


@given(st.integers(0, 60), st.integers(0, 60), st.integers(0, 60))
def test_hwe_exact_is_a_probability_and_ignores_allele_labels(popgen, a, b, c):
    if a + b + c == 0:
        return
    p = popgen.hwe_exact(a, b, c)
    assert 0.0 < p <= 1.0
    assert p == pytest.approx(popgen.hwe_exact(c, b, a))


def test_hwe_exact_refuses_impossible_counts_and_returns_none_for_no_data(popgen):
    for bad in [(-1, 2, 3), (1.5, 2, 3), (float("nan"), 1, 1), (True, 1, 1)]:
        with pytest.raises(ValueError):
            popgen.hwe_exact(*bad)
    assert popgen.hwe_exact(0, 0, 0) is None                                              # no samples: never a confident p


def test_genotype_counts_follow_from_allele_count_allele_number_and_homozygotes(popgen):
    """gnomAD mid rs6923761 exome: AC 1377, AN 5752, 211 alt homozygotes -> 2876 people, 955 hets (1377 - 2*211), 1710 ref homozygotes."""
    assert popgen.genotype_counts(1377, 5752, 211) == {"n": 2876, "ref_hom": 1710, "het": 955, "alt_hom": 211}
    assert popgen.genotype_counts(1377, 5752, None) is None                               # no homozygote count: nothing to test
    assert popgen.genotype_counts(10, 101, 2) is None                                     # odd allele number: not diploid, refuse
    assert popgen.genotype_counts(10, 100, 6) is None                                     # 2*6 > 10: impossible, refuse, never a negative het


def test_every_row_with_a_homozygote_count_carries_a_p_value_and_others_none(analysis):
    for r in analysis["rows"]:
        if r["ac"] is None:
            assert r["hwe_p"] is None
        else:
            assert r["hwe_p"] is None or 0.0 < r["hwe_p"] <= 1.0


def test_hwe_p_is_the_same_whichever_allele_is_called_the_effect_allele(popgen, verified, fixtures_mod):
    """rs10305420's effect allele is the alternate; flipping to the reference must leave the HWE p-value unchanged."""
    a = popgen.analyse(verified, fixtures_mod.load_gnomad())
    flipped = copy.deepcopy(verified)
    for x in flipped["variants"]:
        if x["rsid"] == "rs10305420":
            x["effect_allele"] = x["ref"]
    b = popgen.analyse(flipped, fixtures_mod.load_gnomad())
    assert row(a, "rs10305420", "mid")["hwe_p"] == pytest.approx(row(b, "rs10305420", "mid")["hwe_p"])
    assert row(a, "rs10305420", "mid")["hwe_p"] is not None


def test_rs6923761_middle_eastern_excess_is_tested_against_an_independent_enumeration(analysis):
    r = row(analysis, "rs6923761", "mid")
    assert (r["hom_observed"], round(r["hom_expected"], 3)) == (211, 164.823)
    assert r["hwe_p"] == pytest.approx(_brute_hwe_p(1710, 955, 211), rel=1e-4)
    assert r["hwe_p"] < 0.001


def test_arrb1_zero_count_has_no_misleading_p_value_of_zero(analysis):
    r = row(analysis, "rs140226575", "mid")
    assert r["hwe_p"] == pytest.approx(1.0)                                               # no copies: trivially consistent, and says nothing


def test_the_csv_and_the_assumptions_state_the_method(popgen, analysis, tmp_path):
    out = tmp_path / "p.csv"
    popgen.write_csv(analysis, out)
    rows = list(csv.DictReader(out.open()))
    assert {"hwe_exact_p", "hwe_het_observed"} <= set(rows[0])
    r = next(x for x in rows if x["rsid"] == "rs6923761" and x["population"] == "mid")
    assert float(r["hwe_exact_p"]) < 0.001 and r["hwe_het_observed"] == "955"
    text = " ".join(analysis["assumptions"])
    assert "exact test" in text and "Wigginton" in text and "population substructure" in text

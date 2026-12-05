"""Population frequencies, frequency ratios with 95% CIs and Hardy-Weinberg expectations, from the saved gnomAD fixture.

Known answers come from outside the code: Katz's log method for a ratio of proportions (Altman, Practical Statistics for
Medical Research, 1991, ch. 10; worked by hand below), the Wilson score interval (Wilson 1927; 50/100 gives 0.404 to 0.596 and
0/100 has upper limit z^2/(n+z^2)), and Hardy-Weinberg proportions p^2, 2p(1-p), (1-p)^2 (p = 0.2 gives 0.64, 0.32, 0.04).
"""

import copy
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

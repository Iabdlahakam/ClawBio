"""dbr_t1d: the Sharp 2019 T1D GRS2.

Known answers below are typed by hand from the printed supplement (Tables S1, S3, S5) and Table 1, so no expected value is
taken from the code or the curation under test. Citation: Sharp SA et al., Diabetes Care 2019;42:200-207, doi:10.2337/dc18-1785.
"""

import itertools
import random

import pytest
from hypothesis import given, settings, strategies as st

# Table 1 (UK Biobank European population centile -> GRS2), typed from the paper.
GRID = [(70.2, 11.68), (79.4, 12.36), (90.6, 13.45), (96.8, 14.60), (99.1, 15.65), (99.8, 16.54), (99.9, 17.06)]
DR3, DQ8, HAP_0601 = "rs9273369", "rs9275490", "rs117806464"           # tag SNPs of 05:01-02:01, 03:0X-03:02, 01:03-06:01 (Table S1)
S5_PROTECTIVE_SUM = 2.61                                                # |beta| of the ten negative Table S5 rows
PROTECTIVE_BASELINE = 2 * S5_PROTECTIVE_SUM                             # all ten scored by the risk (non-listed) allele
UNUSABLE = {"rs371250843", "rs149663102", "rs540653847", "rs559242105"}
UNMEASURED_LO, UNMEASURED_HI = -1.88, 1.78 * 2 + 0.24 * 2 + 0.39 * 2      # bounds from the four repeat variants' betas


def zero(model):
    """Dosage 0 of every listed allele (including the 14 HLA tags): the lowest-HLA, all-protective-risk-allele baseline."""
    d = {h.marker: 0 for h in model.haps}
    d.update({t.rsid: 0 for t in model.terms if t.usable})
    return d


def test_every_hla_tag_allele_resolves_and_exactly_the_four_repeat_variants_are_unusable(t1d_model):
    assert all(h.effect_allele for h in t1d_model.haps), [(h.marker, h.reason) for h in t1d_model.haps if not h.effect_allele]
    assert len(t1d_model.haps) == 14 and len(t1d_model.terms) == 53
    assert {t.rsid for t in t1d_model.terms if not t.usable} == UNUSABLE
    assert sum(t.usable for t in t1d_model.terms if t.kind == "non_hla") == 32


def test_dr3_dr4_heterozygote_takes_the_single_interaction_score_not_the_sum(t1d, t1d_model):
    d = zero(t1d_model)
    d[DR3], d[DQ8] = 1, 1
    r = t1d.score(t1d_model, d)
    assert r.drdq == pytest.approx(3.63)                  # Table S3 row 05:01-02:01 x 03:0X-03:02; the independent sum would be 1.26 + 2.08
    assert r.known == pytest.approx(3.63 + PROTECTIVE_BASELINE)
    assert (r.lo, r.hi) == pytest.approx((r.known + UNMEASURED_LO, r.known + UNMEASURED_HI))
    assert not r.complete and set(r.unmeasured) == UNUSABLE


@pytest.mark.parametrize("marker,beta", [(DR3, 0.05), (DQ8, 2.31)])
def test_homozygous_haplotype_takes_the_table_s3_interaction(t1d, t1d_model, marker, beta):
    d = zero(t1d_model)
    d[marker] = 2
    assert t1d.score(t1d_model, d).drdq == pytest.approx(beta)


def test_pair_without_an_interaction_row_is_scored_independently_and_other_terms_add(t1d, t1d_model):
    d = zero(t1d_model)
    d[DQ8], d[HAP_0601] = 1, 1                            # 2.08 + (-2.41); no Table S3 row for this pair
    d["rs3842753"] = 2                                    # INS, listed allele G, beta 0.83
    d["rs2476601"] = 1                                    # PTPN22, listed allele A, beta 0.64
    d["rs3087243"] = 1                                    # CTLA4, listed allele A, beta -0.17: one risk (non-listed) allele
    r = t1d.score(t1d_model, d)
    assert r.drdq == pytest.approx(2.08 - 2.41)
    assert r.known == pytest.approx((2.08 - 2.41) + (PROTECTIVE_BASELINE - 0.17) + 2 * 0.83 + 0.64)


def test_protective_non_hla_snp_is_scored_by_its_risk_allele_so_carrying_it_lowers_the_score(t1d, t1d_model):
    base = zero(t1d_model)
    carrier = dict(base, rs3087243=2)                     # homozygous for the protective listed allele
    assert t1d.score(t1d_model, base).known - t1d.score(t1d_model, carrier).known == pytest.approx(2 * 0.17)


def test_hla_terms_keep_their_listed_sign_unlike_the_non_hla_ones(t1d, t1d_model):
    base = zero(t1d_model)
    carrier = dict(base, rs9378176=1)                     # Table S4 DPB1*0501, beta -0.49, coded to the minor allele
    assert t1d.score(t1d_model, carrier).known - t1d.score(t1d_model, base).known == pytest.approx(-0.49)


def test_more_than_two_haplotype_copies_is_refused_not_scored(t1d, t1d_model):
    d = zero(t1d_model)
    d[DR3], d[DQ8], d[HAP_0601] = 1, 1, 1
    r = t1d.score(t1d_model, d)
    assert r.known is None and r.reason == "DRDQ_INCONSISTENT"


def test_a_missing_dr_dq_marker_makes_the_score_unavailable_with_no_interval(t1d, t1d_model):
    d = zero(t1d_model)
    d[DQ8] = None
    r = t1d.score(t1d_model, d)
    assert r.known is None and r.lo is None and r.hi is None and r.reason == "MISSING_DRDQ"


def test_a_missing_non_hla_term_widens_the_interval_by_its_own_bounds_only(t1d, t1d_model):
    d = zero(t1d_model)
    full = t1d.score(t1d_model, d)
    d["rs3842753"] = None                                 # INS, beta 0.83: scored 0..2 copies
    r = t1d.score(t1d_model, d)
    assert r.known == pytest.approx(full.known)
    assert r.hi - full.hi == pytest.approx(2 * 0.83) and r.lo == pytest.approx(full.lo)


def test_centile_grid_is_the_published_table_1(t1d_model):
    assert [(g.pop_centile, g.grs2) for g in t1d_model.grid] == GRID


@pytest.mark.parametrize("lo,hi,lower,upper", [
    (11.0, 11.0, None, 70.2), (12.0, 12.0, 70.2, 79.4), (14.60, 14.60, 96.8, 99.1),      # a score equal to a grid value is AT that centile
    (17.06, 17.06, 99.9, None), (20.0, 21.0, 99.9, None), (13.0, 15.0, 79.4, 99.1), (5.0, 12.0, None, 79.4)])
def test_centile_bracket_never_interpolates_between_published_points(t1d, t1d_model, lo, hi, lower, upper):
    b = t1d.centile_bracket(t1d_model, lo, hi)
    assert (b["lower"], b["upper"]) == (lower, upper)


@given(st.floats(0, 25, allow_nan=False), st.floats(0, 25, allow_nan=False), st.floats(0, 25, allow_nan=False))
def test_bracket_bounds_are_ordered_and_monotone_in_the_score(t1d, t1d_model, a, b, c):
    a, b = sorted((a, b))
    x, y = t1d.centile_bracket(t1d_model, a, b), t1d.centile_bracket(t1d_model, a, b + abs(c))
    lo_x, lo_y = x["lower"] or 0, y["lower"] or 0
    assert lo_x == lo_y                                    # raising only the upper score never moves the lower centile
    assert (y["upper"] or 101) >= (x["upper"] or 101)


@settings(deadline=None, max_examples=60)
@given(st.data())
def test_interval_contains_every_completion_of_the_unmeasured_terms(t1d, t1d_model, data):
    d = zero(t1d_model)
    for t in t1d_model.terms:
        if t.usable:
            d[t.rsid] = data.draw(st.integers(0, 2))
    keys = [t.rsid for t in t1d_model.terms if t.usable]
    for k in data.draw(st.lists(st.sampled_from(keys), unique=True, max_size=12)):
        d[k] = None
    r = t1d.score(t1d_model, d)
    truth = zero(t1d_model)
    truth.update({k: v for k, v in d.items() if v is not None})
    for k in keys:
        if d[k] is None:
            truth[k] = data.draw(st.integers(0, 2))
    full = t1d.score(t1d_model, truth)
    assert r.lo - 1e-9 <= full.known <= r.hi + 1e-9


def test_score_does_not_depend_on_term_order(t1d, t1d_model):
    rng = random.Random(3)
    d = {t.rsid: rng.randint(0, 2) for t in t1d_model.terms if t.usable}
    d.update({h.marker: 0 for h in t1d_model.haps})
    a = t1d.score(t1d_model, d)
    shuffled = t1d_model.__class__(**{**t1d_model.__dict__, "terms": rng.sample(t1d_model.terms, len(t1d_model.terms))})
    assert t1d.score(shuffled, d).known == pytest.approx(a.known)


def test_scale_check_reproduces_the_published_centile_grid_from_published_frequencies(t1d, t1d_model):
    """The score function, fed genotypes sampled from the published frequencies (HWE, independent loci), must reproduce
    Sharp's Table 1 within 0.8 score units at the 70th to 99th centiles. The literal reading of 'beta x listed allele' for the
    protective non-HLA SNPs fails this by about 5 units: the check is what established the risk-allele convention."""
    q = t1d.simulate_quantiles(t1d_model, n=20000, seed=11, centiles=[g[0] for g in GRID[:5]])
    for (c, published), got in zip(GRID[:5], q):
        assert abs(got - published) < 0.8, (c, published, got)


def test_ensembl_fixture_spot_check_against_an_independently_read_coordinate(fixtures_mod):
    ens = fixtures_mod.load_ensembl()["variants"]
    assert (ens["rs2476601"]["GRCh38"]["chrom"], ens["rs2476601"]["GRCh38"]["pos"]) == ("1", 113834946)   # Ensembl REST read on 2026-12-06


def test_four_dr_dq_tag_snps_cannot_be_strand_resolved_from_an_array_call(t1d_model):
    """Ensembl alleles in the saved fixture (2026-12-06): rs17843689 T/A/C/G, rs12527228 C/A/G/T, rs1794265 C/A/G/T and rs9275490 C/G/T. For each, the allele
    set overlaps its own complement, so a homozygous call is valid on both strands with different dosages (rs9275490: GG is dosage 2 forward, 0 flipped).
    The other ten tags are biallelic with a complement disjoint from their alleles and always resolve. A VCF REF base settles all of them."""
    assert t1d_model.strand_ambiguous_tags() == ["rs12527228", "rs17843689", "rs1794265", "rs9275490"]

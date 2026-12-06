"""dbr_partition: Udler 2018 partitioned polygenic scores (five T2D process clusters).

Known answers are typed by hand from the S3 workbook of Udler et al., PLoS Med 2018;15(9):e1002654 (cluster weights) and the
Methods sentence "GRSs were generated for each cluster by multiplying a variant's genotype dosage by its cluster weight. Only
the top-weighted variants falling above the threshold ... were included" with the cutoff 0.75.
"""

import pytest
from hypothesis import given, settings, strategies as st

ABO, ANKRD55, ZHX3 = "rs505922", "rs459193", "rs17265513"     # S3: ABO beta-cell 1.16922027031 (others < 0.75); ANKRD55 lipodystrophy 1.79894598072; ZHX3 beta-cell 1.36929238605 (obesity 0.5575, liver 0.077: below 0.75)
CLUSTERS = ["beta_cell", "proinsulin", "obesity", "lipodystrophy", "liver"]


def zero(model):
    return {v.rsid: 0 for v in model.variants if v.usable}


def test_known_answer_dosage_times_weight_for_weights_at_or_above_the_cutoff(partition, part_model):
    d = zero(part_model)
    d[ABO], d[ANKRD55] = 2, 1
    r = partition.score(part_model, d)
    assert r.clusters["beta_cell"].known == pytest.approx(2 * 1.169220270310)
    assert r.clusters["lipodystrophy"].known == pytest.approx(1.798945980721)
    assert r.clusters["proinsulin"].known == 0 and r.clusters["obesity"].known == 0 and r.clusters["liver"].known == 0


def test_weights_below_the_cutoff_do_not_contribute(partition, part_model):
    d = zero(part_model)
    d[ABO] = 2                                              # ABO's other weights are 0.04, 0.66, 0.19, 0.44: all below 0.75
    r = partition.score(part_model, d)
    assert [c for c in CLUSTERS if r.clusters[c].known > 0] == ["beta_cell"]


def test_cutoff_is_the_verified_value_from_the_paper(part_model):
    assert part_model.cutoff == 0.75


def test_cluster_names_are_the_published_labels(part_model):
    assert part_model.labels == {"beta_cell": "Beta-Cell", "proinsulin": "Proinsulin", "obesity": "Obesity", "lipodystrophy": "Lipodystrophy", "liver": "Liver"}


def test_a_missing_variant_widens_only_the_clusters_it_is_weighted_in(partition, part_model):
    d = zero(part_model)
    full = partition.score(part_model, d)
    d[ZHX3] = None
    r = partition.score(part_model, d)
    assert r.clusters["beta_cell"].hi - full.clusters["beta_cell"].hi == pytest.approx(2 * 1.369292386054)
    assert r.clusters["beta_cell"].lo == full.clusters["beta_cell"].lo
    assert r.clusters["liver"].hi == full.clusters["liver"].hi
    assert ZHX3 in r.unmeasured and not r.complete


def toy(partition):
    w = lambda **k: {c: k.get(c, 0.0) for c in CLUSTERS}  # noqa: E731
    vs = [partition.PVar("v1", "L1", "A", w(beta_cell=1.0)), partition.PVar("v2", "L2", "A", w(lipodystrophy=1.0))]
    return partition.PartModel(vs, 0.75, {c: c for c in CLUSTERS})


def test_dominant_process_toy_cases(partition):
    m = toy(partition)
    assert partition.score(m, {"v1": 0, "v2": 0}).dominant is None                  # nothing at all
    assert partition.score(m, {"v1": 2, "v2": 0}).dominant == "beta_cell"
    assert partition.score(m, {"v1": 2, "v2": 1}).dominant == "beta_cell"            # shares 1.0 vs 0.5, nothing missing
    assert partition.score(m, {"v1": 2, "v2": 2}).dominant is None                  # a tie names nothing
    assert partition.score(m, {"v1": 1, "v2": 1}).dominant is None


def test_a_missing_variant_removes_a_dominant_call_when_it_could_overturn_it(partition):
    m = toy(partition)
    r = partition.score(m, {"v1": 2, "v2": None})                                    # lipodystrophy could still reach a share of 1.0
    assert r.dominant is None and r.unmeasured == ["v2"]
    assert partition.score(m, {"v1": 2, "v2": None}).clusters["lipodystrophy"].hi == 2.0


def test_the_cutoff_is_inclusive_and_a_weight_just_below_it_is_excluded(partition):
    vs = [partition.PVar("v1", "L1", "A", {**{c: 0.0 for c in CLUSTERS}, "beta_cell": 0.75, "obesity": 0.7499999})]
    m = partition.PartModel(vs, 0.75, {c: c for c in CLUSTERS})
    r = partition.score(m, {"v1": 2})
    assert r.clusters["beta_cell"].known == 1.5 and r.clusters["obesity"].known == 0 and r.clusters["obesity"].n_variants == 0


def test_upper_bound_with_every_usable_variant_at_two_copies_is_the_maximum_attainable_and_bounds_are_ordered(partition, part_model):
    d = {v.rsid: 2 for v in part_model.variants if v.usable}
    r = partition.score(part_model, d)
    for c in CLUSTERS:
        cs = r.clusters[c]
        assert cs.max_possible > 0 and cs.hi == pytest.approx(cs.max_possible) and cs.lo <= cs.known <= cs.hi


@settings(deadline=None, max_examples=50)
@given(st.data())
def test_more_risk_alleles_never_lower_any_cluster_score(partition, part_model, data):
    base = {v.rsid: data.draw(st.integers(0, 1)) for v in part_model.variants if v.usable}
    key = data.draw(st.sampled_from(sorted(base)))
    more = dict(base, **{key: base[key] + 1})
    a, b = partition.score(part_model, base), partition.score(part_model, more)
    assert all(b.clusters[c].known >= a.clusters[c].known - 1e-12 for c in CLUSTERS)


def test_every_unusable_variant_says_why_and_most_are_usable(part_model):
    bad = [v for v in part_model.variants if not v.usable]
    assert all(v.reason for v in bad)
    assert len(bad) <= 0.2 * len(part_model.variants), [(v.rsid, v.reason) for v in bad]


def test_risk_allele_listing_agrees_with_ensembl_for_every_usable_variant(part_model):
    for v in part_model.variants:
        if v.usable:
            assert v.risk_allele in [v.ref, *v.alts]

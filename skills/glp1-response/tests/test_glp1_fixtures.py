"""gnomAD frequencies are a dated, pinned fixture. A re-fetch that disagrees fails; it never updates the fixture."""

import copy
import json
import os

import pytest

IDS = {"rs10305420": "6-39048860-C-T", "rs1800437": "19-45678134-G-C", "rs11760106": "6-39051898-G-T",
       "rs9357296": "6-39011352-A-G", "rs6923761": "6-39066296-G-A", "rs140226575": "11-75267688-G-A"}


@pytest.fixture(scope="module")
def pinned(fixtures_mod):
    return fixtures_mod.load_gnomad()


def test_fixture_is_dated_and_names_its_source(pinned):
    assert pinned["dataset"] == "gnomad_r4" and pinned["reference_genome"] == "GRCh38"
    assert pinned["fetched"] == "2026-12-05"
    assert pinned["api"] == "https://gnomad.broadinstitute.org/api"


def test_fixture_filename_carries_the_date(fixtures_mod):
    assert fixtures_mod.GNOMAD_FIXTURE.name == "gnomad_r4_2026-12-05.json"


def test_all_six_variants_by_variant_id(pinned):
    assert {rs: v["variant_id"] for rs, v in pinned["variants"].items()} == IDS
    for rs, v in pinned["variants"].items():
        assert rs in v["rsids"]


def test_every_population_including_middle_eastern_is_present(pinned):
    want = {"afr", "amr", "asj", "eas", "fin", "mid", "nfe", "sas", "ami", "remaining"}
    for rs, v in pinned["variants"].items():
        pops = v["genome"]["populations"] if v["genome"] else v["exome"]["populations"]
        assert want <= set(pops), (rs, want - set(pops))
        for pid, c in pops.items():
            assert "_" not in pid, "sex-stratified rows are not population groups"
            assert isinstance(c["ac"], int) and isinstance(c["an"], int) and c["an"] > 0


def test_allele_frequency_is_ac_over_an(fixtures_mod, pinned):
    v = pinned["variants"]["rs10305420"]["genome"]["populations"]["nfe"]
    assert fixtures_mod.allele_freq(pinned, "rs10305420", "nfe") == v["ac"] / v["an"]


def test_frequencies_agree_with_the_ones_quoted_in_the_paper(fixtures_mod, pinned):
    """External check: Nature 2026 quotes gnomAD percentages (to the nearest percent): rs10305420 T allele EUR 40,
    MID 38, AMR 28, SAS 20, EAS 16, AFR 7; rs1800437 C allele EAS 21, EUR 20, MID 18, SAS 14, AFR 11, AMR 11."""
    quoted = {"rs10305420": {"nfe": .40, "mid": .38, "amr": .28, "sas": .20, "eas": .16, "afr": .07},
              "rs1800437": {"eas": .21, "nfe": .20, "mid": .18, "sas": .14, "afr": .11, "amr": .11}}
    for rs, pops in quoted.items():
        for pop, q in pops.items():
            assert fixtures_mod.allele_freq(pinned, rs, pop) == pytest.approx(q, abs=0.03), (rs, pop)


def test_fixture_matches_the_curation_ids(sources, pinned):
    for v in sources.load_curation()["variants"]:
        assert pinned["variants"][v["rsid"]]["variant_id"] == v["gnomad_variant_id"]


# --- provenance round trip -----------------------------------------------------------------------------------------

def fetcher_from(fx, mutate=None):
    data = copy.deepcopy(fx)
    if mutate:
        mutate(data)

    def fetch(variant_id):
        for rs, v in data["variants"].items():
            if v["variant_id"] == variant_id:
                return fixture_payload(v)
        raise KeyError(variant_id)
    return fetch


def fixture_payload(v):
    """Re-express a fixture entry the way the gnomAD API serves it, so fetch -> normalise is exercised."""
    def src(s):
        if s is None:
            return None
        return {"ac": s["ac"], "an": s["an"],
                "populations": [{"id": k, "ac": c["ac"], "an": c["an"], "homozygote_count": c["hom"]} for k, c in s["populations"].items()]
                + [{"id": "afr_XX", "ac": 1, "an": 2, "homozygote_count": 0}]}
    return {"variantId": v["variant_id"], "rsids": v["rsids"], "reference_genome": "GRCh38",
            "genome": src(v["genome"]), "exome": src(v["exome"])}


def test_refetch_that_agrees_passes(fixtures_mod, pinned):
    assert fixtures_mod.refetch_and_compare(pinned, fetcher_from(pinned)) == []


def test_refetch_that_disagrees_fails_loudly_and_does_not_update(fixtures_mod, pinned, tmp_path):
    def bump(d):
        d["variants"]["rs10305420"]["genome"]["populations"]["mid"]["ac"] += 1
    before = fixtures_mod.GNOMAD_FIXTURE.read_bytes()
    with pytest.raises(fixtures_mod.ProvenanceMismatch) as e:
        fixtures_mod.assert_refetch_matches(pinned, fetcher_from(pinned, bump))
    assert "rs10305420" in str(e.value) and "mid" in str(e.value)
    assert fixtures_mod.GNOMAD_FIXTURE.read_bytes() == before


def test_a_variant_that_vanished_upstream_fails(fixtures_mod, pinned):
    def gone(variant_id):
        return None
    with pytest.raises(fixtures_mod.ProvenanceMismatch):
        fixtures_mod.assert_refetch_matches(pinned, gone)


def test_normalising_the_api_payload_drops_sex_strata(fixtures_mod, pinned):
    v = pinned["variants"]["rs6923761"]
    out = fixtures_mod.normalise_variant(fixture_payload(v))
    assert out == {k: v[k] for k in out} and "afr_XX" not in out["genome"]["populations"]


@pytest.mark.network
@pytest.mark.skipif(os.environ.get("GLP1_LIVE") != "1", reason="set GLP1_LIVE=1 to re-fetch gnomAD")
def test_live_refetch_still_matches_the_pinned_fixture(fixtures_mod, pinned):
    fixtures_mod.assert_refetch_matches(pinned, fixtures_mod.gnomad_http_fetcher)


# --- coordinates ---------------------------------------------------------------------------------------------------

def test_coordinates_fixture_matches_the_curation(sources):
    table = sources.load_coordinates()
    assert table["rs10305420"] == {"chrom": "6", "GRCh37": 39016636, "GRCh38": 39048860, "ref": "C", "alt": "T"}
    assert table["rs1800437"]["GRCh38"] == 45678134 and table["rs140226575"]["chrom"] == "11"


def test_inconsistent_curation_alleles_are_refused(sources):
    cur = sources.load_curation()
    cur["variants"][0]["ref"], cur["variants"][0]["alt"] = "A", "G"
    with pytest.raises(ValueError):
        sources.load_coordinates(curation=cur)

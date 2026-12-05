"""Build and strand handling. Expected dosages are worked out by hand from the alleles written in each test."""

import itertools

import pytest
from hypothesis import given, strategies as st

from glp1_testkit import COORDS, NO_EFFECT, flip, write_23andme, write_vcf

PERSON = {"rs10305420": "CT", "rs1800437": "CG", "rs11760106": "GT", "rs9357296": "AG", "rs6923761": "GA", "rs140226575": "GG"}


# --- allele / strand resolution ------------------------------------------------------------------------------------

def test_forward_strand_dosage(genotype):
    r = genotype.resolve_dosage(("C", "T"), ref="C", alt="T", effect="T")
    assert (r.status, r.dosage, r.strand) == ("ok", 1, "forward")
    assert genotype.resolve_dosage(("T", "T"), "C", "T", "T").dosage == 2
    assert genotype.resolve_dosage(("C", "C"), "C", "T", "T").dosage == 0


def test_opposite_strand_is_flipped_back(genotype):
    # C/T on the forward strand is G/A on the reverse strand: G/A heterozygote has one T, GG has none, AA has two
    assert genotype.resolve_dosage(("G", "A"), "C", "T", "T") == genotype.Resolution("ok", 1, "flipped")
    assert genotype.resolve_dosage(("G", "G"), "C", "T", "T").dosage == 0
    assert genotype.resolve_dosage(("A", "A"), "C", "T", "T").dosage == 2


def test_a_third_allele_is_refused(genotype):
    assert genotype.resolve_dosage(("C", "A"), "C", "T", "T").status == "allele_mismatch"   # C fits forward, A fits neither orientation
    assert genotype.resolve_dosage(("T", "G"), "C", "T", "T").status == "allele_mismatch"   # mixes both strands


@pytest.mark.parametrize("ref,alt", [("A", "T"), ("T", "A"), ("C", "G"), ("G", "C")])
def test_homozygous_ambiguous_calls_are_refused(genotype, ref, alt):
    for a in (ref, alt):
        r = genotype.resolve_dosage((a, a), ref, alt, effect=alt)
        assert r.status == "ambiguous_strand" and r.dosage is None


@pytest.mark.parametrize("ref,alt", [("A", "T"), ("C", "G")])
def test_heterozygous_ambiguous_call_has_the_same_dosage_on_either_strand_so_it_resolves(genotype, ref, alt):
    r = genotype.resolve_dosage((ref, alt), ref, alt, effect=alt)
    assert (r.status, r.dosage, r.strand) == ("ok", 1, "either")


@given(st.sampled_from(sorted(itertools.permutations("ACGT", 2))), st.sampled_from(["effect", "other"]),
       st.lists(st.sampled_from("ACGT"), min_size=1, max_size=2))
def test_resolution_is_strand_symmetric(genotype, pair, which, alleles):
    """Property: the same person, written on the opposite strand, gets the same status and dosage."""
    ref, alt = pair
    effect = alt if which == "effect" else ref
    a = genotype.resolve_dosage(tuple(alleles), ref, alt, effect)
    b = genotype.resolve_dosage(tuple(flip(x) for x in alleles), ref, alt, effect)
    assert (a.status, a.dosage) == (b.status, b.dosage)


@given(st.sampled_from(sorted(itertools.permutations("ACGT", 2))), st.lists(st.sampled_from("ACGT"), min_size=1, max_size=2))
def test_dosage_is_never_outside_zero_to_ploidy(genotype, pair, alleles):
    ref, alt = pair
    r = genotype.resolve_dosage(tuple(alleles), ref, alt, alt)
    assert r.dosage is None or 0 <= r.dosage <= len(alleles)


# --- parsing -------------------------------------------------------------------------------------------------------

def test_parse_23andme_and_header_build(genotype, tmp_path):
    p = write_23andme(tmp_path / "a.txt", PERSON, build=37)
    parsed = genotype.parse_genotype_file(p)
    assert parsed.fmt == "23andme" and parsed.declared_build == "GRCh37"
    by = {c.rsid: c for c in parsed.calls}
    assert by["rs10305420"].alleles == ("C", "T") and by["rs10305420"].pos == 39016636


def test_parse_ancestrydna(genotype, tmp_path):
    p = tmp_path / "anc.txt"
    p.write_text("#AncestryDNA raw data download\n#This file was generated using build 37.1\n"
                 "rsid\tchromosome\tposition\tallele1\tallele2\nrs10305420\t6\t39016636\tC\tT\nrs9357296\t6\t38979128\t0\t0\n")
    parsed = genotype.parse_genotype_file(p)
    assert parsed.fmt == "ancestrydna" and parsed.declared_build == "GRCh37"
    assert [c.rsid for c in parsed.calls] == ["rs10305420"]            # the 0/0 no-call is dropped
    assert parsed.n_no_call == 1


def test_parse_declared_build_36_and_38(genotype, tmp_path):
    p36 = write_23andme(tmp_path / "b36.txt", {"rs6923761": "GG"}, build=37, header_build=36)
    assert genotype.parse_genotype_file(p36).declared_build == "NCBI36"
    p38 = write_23andme(tmp_path / "b38.txt", {"rs6923761": "GG"}, build=38)
    assert genotype.parse_genotype_file(p38).declared_build == "GRCh38"


def test_parse_vcf_with_ids_and_without(genotype, tmp_path):
    p = write_vcf(tmp_path / "a.vcf", PERSON, build=38)
    parsed = genotype.parse_genotype_file(p)
    assert parsed.fmt == "vcf" and parsed.declared_build == "GRCh38"
    by = {c.rsid: c for c in parsed.calls}
    assert sorted(by["rs10305420"].alleles) == ["C", "T"]
    q = genotype.parse_genotype_file(write_vcf(tmp_path / "b.vcf", PERSON, build=38, with_ids=False))
    assert all(c.rsid is None for c in q.calls) and len(q.calls) == 6


def test_indels_and_no_calls_are_not_genotypes(genotype, tmp_path):
    p = write_23andme(tmp_path / "x.txt", {"rs6923761": "GA"}, extra_lines=("rs1\t1\t100\t--", "rs2\t1\t200\tDI", "rs3\t1\t300\tII"))
    parsed = genotype.parse_genotype_file(p)
    assert [c.rsid for c in parsed.calls] == ["rs6923761"] and parsed.n_no_call == 3


def test_unreadable_file_raises_a_clear_error(genotype, tmp_path):
    p = tmp_path / "junk.txt"
    p.write_text("hello\nworld\n")
    with pytest.raises(genotype.GenotypeFileError):
        genotype.parse_genotype_file(p)


# --- calls for the curated variants --------------------------------------------------------------------------------

@pytest.fixture(scope="module")
def coord_table(sources):
    return sources.load_coordinates()


def calls_for(genotype, coord_table, path):
    parsed = genotype.parse_genotype_file(path)
    return genotype.call_variants(parsed, coord_table)


def test_dosages_for_a_known_person(genotype, coord_table, tmp_path):
    p = write_23andme(tmp_path / "p.txt", PERSON, build=37)
    res = calls_for(genotype, coord_table, p)
    d = {r: c.dosage for r, c in res.calls.items()}
    # hand-worked: effect alleles are T, C, T, G, A, A  ->  CT=1, CG=1 (C), GT=1, AG=1, GA=1, GG=0
    assert d == {"rs10305420": 1, "rs1800437": 1, "rs11760106": 1, "rs9357296": 1, "rs6923761": 1, "rs140226575": 0}
    assert res.build == "GRCh37" and res.positions_verified is True


@pytest.mark.parametrize("build,flipped", [(37, False), (38, False), (37, True), (38, True)])
def test_same_person_gives_the_same_calls_in_either_build_and_either_strand(genotype, coord_table, tmp_path, build, flipped):
    p = write_23andme(tmp_path / "p.txt", PERSON, build=build, flipped=flipped)
    res = calls_for(genotype, coord_table, p)
    d = {r: (c.status, c.dosage) for r, c in res.calls.items()}
    assert d == {"rs10305420": ("ok", 1), "rs1800437": ("ok", 1), "rs11760106": ("ok", 1),
                 "rs9357296": ("ok", 1), "rs6923761": ("ok", 1), "rs140226575": ("ok", 0)}
    assert res.build == f"GRCh{build}"


@pytest.mark.parametrize("build,flipped", [(37, False), (38, False), (37, True), (38, True)])
def test_vcf_without_rsids_is_matched_by_position_in_either_build_and_strand(genotype, coord_table, tmp_path, build, flipped):
    p = write_vcf(tmp_path / "p.vcf", PERSON, build=build, flipped=flipped, with_ids=False)
    res = calls_for(genotype, coord_table, p)
    assert {r: c.dosage for r, c in res.calls.items()} == {
        "rs10305420": 1, "rs1800437": 1, "rs11760106": 1, "rs9357296": 1, "rs6923761": 1, "rs140226575": 0}


def test_homozygous_c_g_variant_refuses_whichever_strand(genotype, coord_table, tmp_path):
    for gt, fl in (("CC", False), ("CC", True), ("GG", False)):
        g = dict(NO_EFFECT, rs1800437=gt)
        res = calls_for(genotype, coord_table, write_23andme(tmp_path / f"{gt}{fl}.txt", g, build=38, flipped=fl))
        c = res.calls["rs1800437"]
        assert c.status == "ambiguous_strand" and c.dosage is None
        assert res.calls["rs10305420"].status == "ok"                 # the refusal does not spread


def test_declared_build_that_contradicts_the_positions_is_refused(genotype, coord_table, tmp_path):
    p = write_23andme(tmp_path / "w.txt", PERSON, build=38, header_build=37)     # GRCh38 positions, header says 37
    res = calls_for(genotype, coord_table, p)
    assert all(c.status == "coordinate_mismatch" for c in res.calls.values())
    assert res.build_conflict is True


def test_rsid_at_the_wrong_position_is_refused_for_that_variant_only(genotype, coord_table, tmp_path):
    p = write_23andme(tmp_path / "m.txt", {"rs10305420": "CT", "rs6923761": "GA"}, build=37)
    text = p.read_text().replace("39016636", "39016000")
    p.write_text(text)
    res = calls_for(genotype, coord_table, p)
    assert res.calls["rs10305420"].status == "coordinate_mismatch"
    assert res.calls["rs6923761"].status == "ok"


def test_build_36_is_accepted_by_rsid_but_flagged_unverified(genotype, coord_table, tmp_path):
    p = write_23andme(tmp_path / "b36.txt", {"rs6923761": "GG", "rs1800437": "CG"}, build=37, header_build=36)
    p.write_text(p.read_text().replace("39034072", "39142050").replace("46181392", "50873232"))   # the Church-file positions
    res = calls_for(genotype, coord_table, p)
    assert res.build == "NCBI36" and res.positions_verified is False
    assert res.calls["rs6923761"].status == "ok" and res.calls["rs6923761"].dosage == 0
    assert res.calls["rs1800437"].status == "ok" and res.calls["rs1800437"].dosage == 1


def test_variants_absent_from_the_file_are_not_on_array_never_zero(genotype, coord_table, tmp_path):
    p = write_23andme(tmp_path / "s.txt", {"rs6923761": "GA"}, build=37)
    res = calls_for(genotype, coord_table, p)
    for r in ("rs10305420", "rs1800437", "rs11760106", "rs9357296", "rs140226575"):
        assert res.calls[r].status == "not_on_array" and res.calls[r].dosage is None


def test_third_allele_at_a_multiallelic_site_is_refused(genotype, coord_table, tmp_path):
    # rs9357296 is A/G/T in Ensembl; the study pair is A/G (complement T/C). An A/T call mixes a forward-only A with a
    # reverse-only T, so it fits neither orientation.
    p = write_23andme(tmp_path / "t.txt", {"rs9357296": "AG"}, build=37)
    p.write_text(p.read_text().replace("\tAG", "\tAT"))
    assert calls_for(genotype, coord_table, p).calls["rs9357296"].status == "allele_mismatch"


def test_order_of_lines_does_not_matter(genotype, coord_table, tmp_path):
    a = calls_for(genotype, coord_table, write_23andme(tmp_path / "a.txt", PERSON))
    b = calls_for(genotype, coord_table, write_23andme(tmp_path / "b.txt", dict(reversed(list(PERSON.items())))))
    assert {r: (c.status, c.dosage) for r, c in a.calls.items()} == {r: (c.status, c.dosage) for r, c in b.calls.items()}

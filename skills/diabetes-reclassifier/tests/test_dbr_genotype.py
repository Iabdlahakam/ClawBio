"""dbr_genotype: build and strand are settled against reference alleles and coordinates, never guessed.

The panel below is typed by hand (not read from any fixture) so no expected value comes from the code under test.
"""

import pytest
from hypothesis import given, settings, strategies as st

COMP = {"A": "T", "T": "A", "C": "G", "G": "C"}
# rsid -> chrom, GRCh37 pos, GRCh38 pos, ref, effect(listed) allele, alts
PANEL = {
    "rsA": {"chrom": "1", "GRCh37": 1000, "GRCh38": 2000, "ref": "G", "alts": ["A"], "effect": "A"},
    "rsC": {"chrom": "2", "GRCh37": 3000, "GRCh38": 4000, "ref": "C", "alts": ["T"], "effect": "T"},
    "rsPAL": {"chrom": "3", "GRCh37": 5000, "GRCh38": 6000, "ref": "A", "alts": ["T"], "effect": "T"},   # A/T: palindromic
}


def w23(path, rows, build=37, header=True):
    lines = ([f"# We are using reference human assembly build {build}."] if header else []) + ["# rsid\tchromosome\tposition\tgenotype"]
    for rs, chrom, pos, gt in rows:
        lines.append(f"{rs}\t{chrom}\t{pos}\t{gt}")
    path.write_text("\n".join(lines) + "\n")
    return path


def wvcf(path, recs, ref="GRCh38", ids=True):
    lines = ["##fileformat=VCFv4.2", f"##reference={ref}", "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tS1"]
    for rs, chrom, pos, r, a, gt in recs:
        lines.append(f"{chrom}\t{pos}\t{rs if ids else '.'}\t{r}\t{a}\t.\tPASS\t.\tGT\t{gt}")
    path.write_text("\n".join(lines) + "\n")
    return path


def call(genotype, parsed, **kw):
    return genotype.call_panel(parsed, PANEL, **kw)


def test_23andme_dosage_and_declared_build(genotype, tmp_path):
    p = genotype.parse_genotype_file(w23(tmp_path / "a.txt", [("rsA", "1", 1000, "GA"), ("rsC", "2", 3000, "CC")], build=37))
    r = call(genotype, p)
    assert (p.kind, p.declared_build) == ("array", "GRCh37")
    assert r.calls["rsA"].dosage == 1 and r.calls["rsC"].dosage == 0 and r.build == "GRCh37" and r.positions_verified


def test_ancestrydna_five_column(genotype, tmp_path):
    f = tmp_path / "anc.txt"
    f.write_text("#AncestryDNA raw data\nrsid\tchromosome\tposition\tallele1\tallele2\nrsA\t1\t1000\tA\tA\nrsC\t2\t3000\tC\tT\n")
    r = call(genotype, genotype.parse_genotype_file(f))
    assert r.calls["rsA"].dosage == 2 and r.calls["rsC"].dosage == 1


def test_vcf_phased_genotype_and_multiallelic_alt(genotype, tmp_path):
    f = wvcf(tmp_path / "a.vcf", [("rsA", "1", 2000, "G", "A,C", "1|0"), ("rsC", "2", 4000, "C", "T", "1/1")])
    p = genotype.parse_genotype_file(f)
    r = call(genotype, p)
    assert p.kind == "vcf" and r.calls["rsA"].dosage == 1 and r.calls["rsC"].dosage == 2 and r.build == "GRCh38"


@pytest.mark.parametrize("build", [37, 38])
@pytest.mark.parametrize("flipped", [False, True])
def test_same_person_same_dosage_on_either_build_and_strand(genotype, tmp_path, build, flipped):
    gt = {"rsA": "GA", "rsC": "TT"}
    rows = []
    for rs, g in gt.items():
        e = PANEL[rs]
        rows.append((rs, e["chrom"], e[f"GRCh{build}"], "".join(COMP[x] for x in g) if flipped else g))
    r = call(genotype, genotype.parse_genotype_file(w23(tmp_path / "x.txt", rows, build=build)))
    assert (r.calls["rsA"].dosage, r.calls["rsC"].dosage) == (1, 2)
    assert r.build == f"GRCh{build}"


def test_palindromic_homozygote_on_an_array_is_refused_but_heterozygote_is_not(genotype, tmp_path):
    hom = call(genotype, genotype.parse_genotype_file(w23(tmp_path / "h.txt", [("rsPAL", "3", 5000, "TT")])))
    het = call(genotype, genotype.parse_genotype_file(w23(tmp_path / "e.txt", [("rsPAL", "3", 5000, "AT")])))
    assert hom.calls["rsPAL"].status == "ambiguous_strand" and hom.calls["rsPAL"].dosage is None
    assert het.calls["rsPAL"].status == "ok" and het.calls["rsPAL"].dosage == 1


def test_palindromic_vcf_is_settled_by_the_reference_base_not_refused(genotype, tmp_path):
    fwd = wvcf(tmp_path / "f.vcf", [("rsPAL", "3", 6000, "A", "T", "1/1")])
    flp = wvcf(tmp_path / "g.vcf", [("rsPAL", "3", 6000, "T", "A", "1/1")])      # same person, alleles complemented
    assert call(genotype, genotype.parse_genotype_file(fwd)).calls["rsPAL"].dosage == 2
    r = call(genotype, genotype.parse_genotype_file(flp)).calls["rsPAL"]
    assert r.dosage == 2 and r.strand == "flipped"


def test_a_third_allele_is_an_allele_mismatch(genotype, tmp_path):
    r = call(genotype, genotype.parse_genotype_file(w23(tmp_path / "m.txt", [("rsA", "1", 1000, "AC")])))
    assert r.calls["rsA"].status == "allele_mismatch"


def test_declared_build_contradicting_positions_refuses_positional_calls(genotype, tmp_path):
    f = wvcf(tmp_path / "c.vcf", [("rsA", "1", 1000, "G", "A", "0/1")], ref="GRCh38", ids=False)     # position is the GRCh37 one
    r = call(genotype, genotype.parse_genotype_file(f))
    assert r.build_conflict and r.calls["rsA"].status == "coordinate_mismatch" and r.calls["rsA"].dosage is None


def test_rsid_with_wrong_position_is_a_coordinate_mismatch(genotype, tmp_path):
    r = call(genotype, genotype.parse_genotype_file(w23(tmp_path / "w.txt", [("rsA", "1", 1234, "GA"), ("rsC", "2", 3000, "CT")])))
    assert r.calls["rsA"].status == "coordinate_mismatch"


def test_build_36_is_matched_by_rsid_and_flagged_unverified(genotype, tmp_path):
    r = call(genotype, genotype.parse_genotype_file(w23(tmp_path / "b36.txt", [("rsA", "1", 777, "GA")], build=36)))
    assert r.build == "NCBI36" and not r.positions_verified and r.calls["rsA"].dosage == 1


def test_missing_variant_is_not_on_array_and_wgs_mode_assumes_reference_only_for_vcf(genotype, tmp_path):
    arr = genotype.parse_genotype_file(w23(tmp_path / "n.txt", [("rsC", "2", 3000, "CT")]))
    assert call(genotype, arr).calls["rsA"].status == "not_on_array"
    assert call(genotype, arr, assume_reference_if_absent=True).calls["rsA"].status == "not_on_array"      # an array cannot assume it
    vcf = genotype.parse_genotype_file(wvcf(tmp_path / "n.vcf", [("rsC", "2", 4000, "C", "T", "0/1")]))
    r = call(genotype, vcf, assume_reference_if_absent=True).calls["rsA"]
    assert r.status == "assumed_reference" and r.dosage == 0           # effect A, reference G


def test_garbage_is_refused(genotype, tmp_path):
    f = tmp_path / "g.txt"
    f.write_text("hello world\nthis is not genotype data\n")
    with pytest.raises(genotype.GenotypeFileError):
        genotype.parse_genotype_file(f)


def test_vcf_records_keep_indels_and_respect_the_keep_predicate(genotype, tmp_path):
    f = wvcf(tmp_path / "i.vcf", [(".", "7", 100, "CAG", "C", "0/1"), (".", "7", 900, "A", "G", "1/1")])
    p = genotype.parse_genotype_file(f, keep=lambda chrom, pos: pos < 500)
    assert [(r.pos, r.ref, r.alts, r.gt) for r in p.records] == [(100, "CAG", ("C",), ("CAG", "C"))]


@given(st.sampled_from(["GG", "GA", "AG", "AA"]), st.booleans(), st.sampled_from([37, 38]))
@settings(deadline=None, max_examples=40)
def test_dosage_is_invariant_to_allele_order_strand_and_build(genotype, tmp_path_factory, gt, flipped, build):
    tmp = tmp_path_factory.mktemp("p")
    e = PANEL["rsA"]
    g = "".join(COMP[x] for x in gt) if flipped else gt
    r = call(genotype, genotype.parse_genotype_file(w23(tmp / "x.txt", [("rsA", "1", e[f"GRCh{build}"], g)], build=build)))
    assert r.calls["rsA"].dosage == gt.count("A")


@given(st.text(alphabet="ACGT", min_size=1, max_size=6), st.text(alphabet="ACGT", min_size=1, max_size=6), st.text(alphabet="ACGT", max_size=8), st.text(alphabet="ACGT", max_size=8))
def test_minimal_representation_preserves_the_edit_and_is_idempotent(genotype, ref, alt, left, right):
    seq = left + ref + right
    pos, r, a = genotype.minimal_variant(len(left) + 1, ref, alt)
    assert r != a or ref == alt
    assert seq[: pos - 1] + a + seq[pos - 1 + len(r):] == left + alt + right
    assert genotype.minimal_variant(pos, r, a) == (pos, r, a)


def test_resolve_panel_gives_forward_strand_genotype_strings_for_ancestry_snps(genotype, tmp_path):
    panel = {"rsA": {"ref": "G", "alt": "A"}, "rsC": {"ref": "C", "alt": "T"}, "rsPAL": {"ref": "A", "alt": "T"}}
    f = w23(tmp_path / "p.txt", [("rsA", "1", 1000, "CT"), ("rsC", "2", 3000, "CT"), ("rsPAL", "3", 5000, "TT")])     # rsA written on the opposite strand
    got = genotype.resolve_panel(genotype.parse_genotype_file(f), panel)
    assert got["rsA"] in ("GA", "AG") and got["rsC"] in ("CT", "TC") and "rsPAL" not in got              # the palindromic homozygote is left out, not guessed


def test_a_vcf_genotype_with_an_allele_outside_the_panel_pair_is_a_mismatch_not_a_dosage(genotype):
    """REF agrees with the panel (so the strand is settled) but the sample carries a third allele: the panel cannot say what that is."""
    r = genotype.resolve_dosage(("A", "T"), ref="A", other="G", effect="G", call_ref="A")
    assert r.status == "allele_mismatch" and r.dosage is None
    r = genotype.resolve_dosage(("T", "T"), ref="A", other="G", effect="G", call_ref="T")           # opposite-strand REF, alleles T/T = A/A on forward: fine
    assert r.status == "ok" and r.dosage == 0 and r.strand == "flipped"
    r = genotype.resolve_dosage(("T", "C"), ref="A", other="G", effect="G", call_ref="T")           # flipped REF, but C is G's complement and T is A's: both in pair
    assert r.status == "ok" and r.dosage == 1
    r = genotype.resolve_dosage(("T", "A"), ref="A", other="G", effect="G", call_ref="T")           # flipped REF, but 'A' flips to T which is not in {A, G}
    assert r.status == "allele_mismatch"

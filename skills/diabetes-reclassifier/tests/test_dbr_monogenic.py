"""dbr_monogenic: a variant with an existing ClinGen expert-panel classification returns that classification, byte for byte.

Hand-typed known answer (ClinVar eutils esummary read independently on 2026-12-06): VCV004887955, NM_000162.5(GCK):c.500G>C
(p.Trp167Ser), SPDI NC_000007.14:44150047:C:G = GRCh38 7:44150048 C>G, GRCh37 7:44189647, "Likely pathogenic",
"reviewed by expert panel", last evaluated 2026-08-21, submitter ClinGen Monogenic Diabetes Variant Curation Expert Panel.
"""

import copy
import json

import pytest

GCK_VAR = {"chrom": "7", "g38": 44150048, "g37": 44189647, "ref": "C", "alt": "G"}


def vcf(path, recs, ref="GRCh38"):
    lines = ["##fileformat=VCFv4.2", f"##reference={ref}", "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tS1"]
    for chrom, pos, r, a, gt in recs:
        lines.append(f"{chrom}\t{pos}\t.\t{r}\t{a}\t.\tPASS\t.\tGT\t{gt}")
    path.write_text("\n".join(lines) + "\n")
    return path


def run(mono, genotype, verified, ensembl, clinvar, tmp_path, recs, ref="GRCh38", kind_file="v.vcf", **kw):
    f = vcf(tmp_path / kind_file, recs, ref)
    parsed = genotype.parse_genotype_file(f)
    return mono.screen(parsed, verified, ensembl, clinvar, **kw)


def gene_site(ensembl, gene, build="GRCh38", offset=5000):
    g = ensembl["genes"][gene][build]
    return g["chrom"], g["start"] + offset


def test_known_expert_panel_variant_returns_the_published_assertion_unchanged(mono, genotype, verified, ensembl, clinvar, tmp_path):
    r = run(mono, genotype, verified, ensembl, clinvar, tmp_path, [("7", GCK_VAR["g38"], "C", "G", "0/1")])
    assert r["status"] == "SCREENED" and r["build"] == "GRCh38"
    (f,) = [x for x in r["findings"] if x["vcv"] == "VCV004887955"]
    assert (f["gene"], f["classification"], f["review_status"], f["last_evaluated"], f["zygosity"]) == ("GCK", "Likely pathogenic", "reviewed by expert panel", "2026-08-21", "heterozygous")
    assert f["submitter"] == "ClinGen Monogenic Diabetes Variant Curation Expert Panel" and f["grade"] == "EXPERT_PANEL"
    assert f["spec"] == {"id": "GN086", "version": "3.1"}


def test_same_variant_on_grch37_or_with_flipped_strand_gives_the_same_classification(mono, genotype, verified, ensembl, clinvar, tmp_path):
    a = run(mono, genotype, verified, ensembl, clinvar, tmp_path, [("7", GCK_VAR["g38"], "C", "G", "0/1")], kind_file="a.vcf")
    b = run(mono, genotype, verified, ensembl, clinvar, tmp_path, [("7", GCK_VAR["g37"], "C", "G", "0/1")], ref="GRCh37", kind_file="b.vcf")
    c = run(mono, genotype, verified, ensembl, clinvar, tmp_path, [("7", GCK_VAR["g38"], "G", "C", "0/1")], kind_file="c.vcf")      # alleles complemented
    key = lambda r: [(x["vcv"], x["classification"], x["zygosity"]) for x in r["findings"]]  # noqa: E731
    assert key(a) == key(b) == key(c) == [("VCV004887955", "Likely pathogenic", "heterozygous")]
    assert (b["build"], c["flipped_strand_sites"]) == ("GRCh37", 1)


@pytest.mark.parametrize("build", ["GRCh38", "GRCh37"])
def test_every_expert_panel_record_round_trips_with_its_own_classification(mono, genotype, verified, ensembl, clinvar, tmp_path, build):
    """Whatever the classification (Pathogenic ... Benign, VUS, conflicting), the screen returns the record's own string, on either build."""
    wrong = []
    for rec in clinvar["records"][::5]:                                        # every 5th record: broad but quick
        shift = rec["offset_37_minus_38"] if build == "GRCh37" else 0
        ref, alt, pos = rec["deleted"], rec["inserted"], rec["pos0_grch38"] + 1
        if not ref or not alt:                                                 # a pure insertion or deletion is written with an anchor base, as a VCF does
            ref, alt, pos = "A" + ref, "A" + alt, rec["pos0_grch38"]
        r = run(mono, genotype, verified, ensembl, clinvar, tmp_path, [(rec["chrom"], pos + shift, ref, alt, "1/1")], ref=build, kind_file="rt.vcf")
        got = [x["classification"] for x in r["findings"] if x["vcv"] == rec["vcv"]]
        if got != [rec["classification"]]:
            wrong.append((rec["vcv"], rec["classification"], got))
    assert not wrong, wrong[:5]


def test_grch37_to_grch38_offset_is_constant_within_each_gene(clinvar):
    """The lift of indels to GRCh37 is an exact per-gene shift only while this holds; a refreshed fixture that breaks it must fail here."""
    offsets = {}
    for rec in clinvar["records"]:
        offsets.setdefault(rec["gene"], set()).add(rec["offset_37_minus_38"])
    assert {g: sorted(v) for g, v in offsets.items()} == {"GCK": [39599], "HNF1A": [437803], "HNF4A": [-1371360]}     # read independently from ClinVar variation_loc, 2026-12-06


def test_a_person_gets_identical_findings_from_a_grch37_and_a_grch38_vcf_including_an_indel(mono, genotype, verified, ensembl, clinvar, tmp_path):
    rec = next(r for r in clinvar["records"] if r["gene"] == "GCK" and r["deleted"] and not r["inserted"] and r["classification"] in ("Pathogenic", "Likely pathogenic"))
    p38 = rec["pos0_grch38"]
    outs = {}
    for build, shift in (("GRCh38", 0), ("GRCh37", rec["offset_37_minus_38"])):
        recs = [(rec["chrom"], p38 + shift, "A" + rec["deleted"], "A", "0/1"), ("7", GCK_VAR["g38"] + (39599 if build == "GRCh37" else 0), "C", "G", "0/1")]
        outs[build] = run(mono, genotype, verified, ensembl, clinvar, tmp_path, recs, ref=build, kind_file=f"{build}.vcf")["findings"]
    assert outs["GRCh38"] == outs["GRCh37"] and len(outs["GRCh38"]) == 2


def test_a_variant_without_an_expert_panel_record_is_never_classified_generically(mono, genotype, verified, ensembl, clinvar, tmp_path):
    chrom, pos = gene_site(ensembl, "GCK", offset=100)
    r = run(mono, genotype, verified, ensembl, clinvar, tmp_path, [(chrom, pos, "A", "G", "0/1")])
    assert r["findings"] == [] and r["unclassified_sites"] == 1
    blob = json.dumps(r).lower()
    assert "pathogenic" not in blob and "acmg" not in blob.replace("acmg/amp variant interpretation guidelines", "")


def test_a_variant_in_a_gene_clingen_refuted_is_not_reported_and_the_gene_is_named_as_excluded(mono, genotype, verified, ensembl, clinvar, tmp_path):
    assert {"BLK", "KLF11", "PAX4", "APPL1"} <= set(mono.refuted_genes(verified))
    chrom, pos = gene_site(ensembl, "BLK")
    r = run(mono, genotype, verified, ensembl, clinvar, tmp_path, [(chrom, pos, "A", "G", "1/1"), ("7", GCK_VAR["g38"], "C", "G", "0/1")])
    blob = json.dumps(r)
    assert str(pos) not in blob and r["unclassified_sites"] == 0
    assert "BLK" in r["excluded_refuted_genes"] and [x["gene"] for x in r["findings"]] == ["GCK"]


def test_array_data_cannot_be_screened(mono, genotype, verified, ensembl, clinvar, tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("# We are using reference human assembly build 37.\n# rsid\tchromosome\tposition\tgenotype\nrs1\t1\t100\tAA\n")
    r = mono.screen(genotype.parse_genotype_file(f), verified, ensembl, clinvar)
    assert r["status"] == "REFUSED" and r["reason_code"] == "ARRAY_CANNOT_COVER_CODING_REGIONS" and r["findings"] == []


def test_a_vcf_with_no_records_in_the_screened_genes_is_not_assessable_not_negative(mono, genotype, verified, ensembl, clinvar, tmp_path):
    r = run(mono, genotype, verified, ensembl, clinvar, tmp_path, [("1", 123456, "A", "G", "0/1")])
    assert r["status"] == "NOT_ASSESSABLE" and r["reason_code"] == "NO_RECORDS_IN_SCREENED_GENES"


def test_a_gene_with_no_records_is_reported_as_not_covered_rather_than_clear(mono, genotype, verified, ensembl, clinvar, tmp_path):
    chrom, pos = gene_site(ensembl, "GCK", offset=100)
    r = run(mono, genotype, verified, ensembl, clinvar, tmp_path, [(chrom, pos, "A", "G", "0/1")])
    cov = {g["gene"]: g["covered"] for g in r["genes"]}
    assert cov["GCK"] is True and cov["HNF1A"] is False and cov["HNF4A"] is False


def test_declared_build_that_contradicts_the_gene_positions_is_refused(mono, genotype, verified, ensembl, clinvar, tmp_path):
    r = run(mono, genotype, verified, ensembl, clinvar, tmp_path, [("7", GCK_VAR["g38"], "C", "G", "0/1")], ref="GRCh37")
    assert r["status"] == "REFUSED" and r["reason_code"] == "BUILD_CONFLICT" and r["findings"] == []


def test_homozygous_reference_and_no_calls_are_not_variants(mono, genotype, verified, ensembl, clinvar, tmp_path):
    r = run(mono, genotype, verified, ensembl, clinvar, tmp_path, [("7", GCK_VAR["g38"], "C", "G", "0/0"), ("7", GCK_VAR["g38"] + 1000, "A", "G", "./.")])
    assert r["findings"] == [] and r["unclassified_sites"] == 0


def test_homozygous_alternate_is_recorded_as_such(mono, genotype, verified, ensembl, clinvar, tmp_path):
    r = run(mono, genotype, verified, ensembl, clinvar, tmp_path, [("7", GCK_VAR["g38"], "C", "G", "1/1")])
    assert [x["zygosity"] for x in r["findings"]] == ["homozygous"]


def test_a_withheld_specification_means_the_gene_is_not_screened_and_never_falls_back(mono, genotype, verified, ensembl, clinvar, tmp_path):
    broken = copy.deepcopy(verified)
    for s in broken["monogenic"]["specifications"]:
        if "GENE=GCK" in s["quote"]:
            s["verified"] = False
    r = run(mono, genotype, broken, ensembl, clinvar, tmp_path, [("7", GCK_VAR["g38"], "C", "G", "0/1")])
    assert r["findings"] == [] and "GCK" not in [g["gene"] for g in r["genes"]] and "GCK" in r["genes_without_specification"]


def test_specification_routing_comes_from_the_registry_claims(mono, verified):
    s = mono.spec_genes(verified)
    assert {g: (v["id"], v["version"]) for g, v in s.items()} == {"GCK": ("GN086", "3.1"), "HNF1A": ("GN017", "3.1"), "HNF4A": ("GN085", "4.0")}


def test_a_gene_cannot_be_both_specified_and_refuted(mono, verified):
    assert not set(mono.spec_genes(verified)) & set(mono.refuted_genes(verified))


def test_a_gene_with_a_refuted_and_a_definitive_assertion_is_not_called_refuted(mono, verified):
    v = copy.deepcopy(verified)
    v["monogenic"]["gene_validity"].append({"quote": "GENE=BLK DISEASE=monogenic diabetes MONDO=MONDO:0015967 MOI=AD CLASSIFICATION=Definitive DATE=2030-01-01 GCEP=Monogenic Diabetes Gene Curation Expert Panel", "source": "clingen_gv", "verified": True})
    assert "BLK" not in mono.refuted_genes(v)


def test_unverified_gene_validity_rows_are_ignored(mono, verified):
    v = copy.deepcopy(verified)
    for g in v["monogenic"]["gene_validity"]:
        if "GENE=BLK " in g["quote"]:
            g["verified"] = False
    assert "BLK" not in mono.refuted_genes(v)

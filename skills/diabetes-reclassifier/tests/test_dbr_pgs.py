"""dbr_pgs: the type 1 diabetes score taken from the PGS Catalog harmonised scoring file instead of weights curated from a paper.

Known answers come from outside the repo: the PGS Catalog REST API and FTP scoring files, retrieved 2026-12-06 (saved under
fixtures/ with their SHA-256). Examples: PGS000021 (GRS1, Oram 2016, DOI 10.2337/dc15-1111) has 33 rows of which 8 are HLA rows
with no rsID or position; PGS000023 (AA_GRS, Onengut-Gumuscu 2019) has 7 SNP rows; the catalogue's performance records for the
34 type 1 diabetes scores (175 of them) hold no score distribution.
"""

import copy
import importlib.util
import json
import math
import sys
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

ROOT = Path(__file__).resolve().parents[3]
# effect_weight column of PGS000023_hmPOS_GRCh37.txt.gz as printed by the PGS Catalog (retrieved 2026-12-06), in file order
PRINTED = [1.801, 1.702, 1.367, 1.079, 0.839, 0.403, 0.295]
SYNTH_HEADER = "#pgs_id=PGSX\n#variants_number={n}\n"
COLS = "rsID\teffect_allele\teffect_weight\tis_haplotype\tis_diplotype\timputation_method\tlocus_name\tvariant_type\tvariant_description\tOR\thm_source\thm_rsID\thm_chr\thm_pos\thm_inferOtherAllele\n"


def snp(rs, ea, w, chrom="1", pos=100, other="G"):
    return f"{rs}\t{ea}\t{w}\tFalse\tFalse\t\tGENE\t\t\t1.1\tENSEMBL\t{rs}\t{chrom}\t{pos}\t{other}\n"


def hla(name, w):
    return f"\t{name}\t{w}\tFalse\tTrue\tSNP2HLA\tHLA-DRB1\tHLA_serotype\tmarker=[rs1-?]\t2.0\tUnknown\t\t\t\t\n"


@pytest.fixture(scope="session")
def pgs(sources, genotype, fixtures_mod, oram):
    from dbr_testkit import load
    return load("dbr_pgs")


@pytest.fixture(scope="session")
def cands(pgs):
    return pgs.load_candidates()


# --- parsing the harmonised scoring file ------------------------------------------------------------------------------

def test_parse_marks_rows_a_genotype_file_cannot_score(pgs):
    text = SYNTH_HEADER.format(n=4) + COLS + snp("rs1", "A", 0.5) + hla("HLA-DR3/HLA-DR4; HLA-DQ8", 3.87) + \
        f"\tA\t0.2\tFalse\tFalse\t\tG\t\t\t1.0\tUnknown\t\t\t\t\n" + snp("rs2", "AT", 0.1)
    sf = pgs.parse_scoring_text(text)
    assert [r.unscoreable_reason for r in sf.rows] == [None, "HLA_IMPUTED_NOT_A_NUCLEOTIDE", "NO_RSID", "EFFECT_ALLELE_NOT_A_SNV"]
    assert sf.header["pgs_id"] == "PGSX"


def test_parse_reads_the_harmonised_rsid_and_position(pgs):
    r = pgs.parse_scoring_text(COLS + snp("rs9", "C", -0.3, chrom="6", pos=32000000)).rows[0]
    assert (r.rsid, r.effect_allele, r.weight, r.chrom, r.pos) == ("rs9", "C", -0.3, "6", 32000000)


@settings(deadline=None, max_examples=60)
@given(st.lists(st.tuples(st.sampled_from("ACGT"), st.floats(-3, 3, allow_nan=False), st.booleans()), min_size=0, max_size=20))
def test_property_every_row_is_scoreable_or_has_one_reason(pgs, items):
    text = COLS + "".join(snp(f"rs{i}", a, w) if ok else hla(f"HLA-{a}", w) for i, (a, w, ok) in enumerate(items))
    sf = pgs.parse_scoring_text(text)
    assert len(sf.rows) == len(items)
    assert sum(r.unscoreable_reason is None for r in sf.rows) == sum(ok for _, _, ok in items)


@pytest.mark.parametrize("w", ["nan", "inf", "-inf"])
def test_a_non_finite_weight_is_never_scoreable(pgs, w):
    assert pgs.parse_scoring_text(COLS + snp("rs1", "A", w)).rows[0].unscoreable_reason == "WEIGHT_NOT_FINITE"


@pytest.mark.parametrize("chrom,pos,inside", [("6", 24_999_999, False), ("6", 25_000_000, True), ("6", 34_000_000, True), ("6", 34_000_001, False), ("7", 30_000_000, False)])
def test_mhc_region_is_chr6_25_to_34_mb_on_grch37(pgs, chrom, pos, inside):
    s = pgs.summarise_scoring(pgs.parse_scoring_text(COLS + snp("rs1", "A", 0.1, chrom=chrom, pos=pos)))
    assert s["mhc_snps"] == int(inside)


def test_performance_summary_finds_a_distribution_metric_only_when_one_is_named(pgs):
    def rec(name):
        return {"id": "PPM1", "phenotyping_reported": "T1D", "sampleset": {"samples": [{"sample_number": 10, "ancestry_broad": "European", "cohorts": [{"name_short": "UKB"}]}]},
                "performance_metrics": {"effect_sizes": [], "class_acc": [{"name_short": name, "estimate": 0.7}], "othermetrics": []}}
    assert pgs.summarise_performance([rec("AUROC")])["distribution_metrics"] == []
    assert pgs.summarise_performance([rec("PGS mean (controls)")])["distribution_metrics"] == ["PGS mean (controls)"]
    assert pgs.summarise_performance([rec("AUROC")])["auroc"][0]["cohorts"] == ["UKB"]


# --- the candidate list and the choice ---------------------------------------------------------------------------------

def test_the_catalogue_search_is_recorded_with_its_date_and_source(cands):
    assert cands["retrieved"] == "2026-12-06"
    assert cands["trait"]["id"] == "MONDO_0005147" and cands["trait"]["label"] == "type 1 diabetes mellitus"
    assert len(cands["candidates"]) == 34 == cands["n_scores_in_catalogue_for_trait"]
    assert "pgscatalog.org/rest" in cands["source"]


def test_every_candidate_carries_what_the_brief_asks_for(cands):
    for c in cands["candidates"]:
        assert c["id"].startswith("PGS") and isinstance(c["variants_number"], int)
        assert {"hla_rows", "dev_cohorts", "eval_cohorts", "dev_ancestry", "eval_ancestry", "license", "inspected"} <= set(c)
        assert c["license"].startswith("PGS obtained from the Catalog should be cited")


def test_known_catalogue_facts_for_grs1_and_aa_grs(cands):
    by = {c["id"]: c for c in cands["candidates"]}
    g1, aa = by["PGS000021"], by["PGS000023"]
    assert (g1["name"], g1["variants_number"], g1["hla_rows"], g1["scoreable_rows"]) == ("GRS1", 33, 8, 25)
    assert g1["publication"]["doi"] == "10.2337/dc15-1111" and "WTCCC" in g1["dev_cohorts"]
    assert (aa["name"], aa["variants_number"], aa["hla_rows"], aa["scoreable_rows"], aa["mhc_snps"]) == ("AA_GRS", 7, 0, 7, 5)
    eur = [a for a in aa["performance"]["auroc"] if a["ancestry"] == "European"]
    assert [(a["estimate"], a["n"], a["cohorts"]) for a in eur] == [(0.77, 8417, ["BBofA"])]           # the only European-only evaluation
    mixed = {a["estimate"]: a for a in aa["performance"]["auroc"] if a["cohorts"] in (["MGBB"], ["BioMe"])}
    assert set(mixed) == {0.781, 0.817} and all("African American" in a["ancestry"] for a in mixed.values())    # multi-ancestry sample sets, not European-only
    assert any(a["ancestry"] == "African unspecified" and a["n"] == 3949 and a["estimate"] == 0.87 for a in aa["performance"]["auroc"])


def test_the_catalogue_holds_no_score_distribution(cands):
    s = cands["performance_scan"]
    assert s["n_scores"] == 34 and s["n_records"] == 175 and s["distribution_metrics_found"] == []


def test_selection_picks_pgs004174_and_says_why(pgs, cands):
    sel = pgs.select_candidate(cands["candidates"])
    assert sel["chosen"] == "PGS004174"
    by = {r["id"]: r for r in sel["table"]}
    assert by["PGS000021"]["passes"] is False and "ALL_SCOREABLE" in by["PGS000021"]["failed"]
    assert by["PGS000023"]["failed"] == ["DEVELOPED_IN_EUROPEAN"]            # the African-ancestry score is not applied to the European-only gate
    assert "NOT_INSPECTED" in by["PGS005398"]["failed"]
    assert by["PGS000833"]["passes"] is False and "TAGS_HLA_REGION" in by["PGS000833"]["failed"]
    assert len(sel["table"]) == 34 and sel["rules"] and sel["reason"]


def _c(i, n, hla_rows=0, scoreable=None, mhc=1, auroc=(0.8,), inspected=True, dev=None):
    return {"id": f"PGS{i:06d}", "variants_number": n, "inspected": inspected, "hla_rows": hla_rows, "scoreable_rows": n - hla_rows if scoreable is None else scoreable,
            "mhc_snps": mhc, "performance": {"auroc": [{"estimate": a} for a in auroc]}, "dev_ancestry": {"EUR": 100} if dev is None else dev}


def test_each_rule_excludes_what_it_names(pgs):
    cs = [_c(1, 10), _c(2, 5, inspected=False), _c(3, 4, hla_rows=1), _c(4, 3, mhc=0), _c(5, 2, auroc=()), _c(6, 1, dev={"AFR": 100}), _c(7, 1, dev={}), _c(8, 1, dev={"EUR": 49.9, "AFR": 50.1})]
    sel = pgs.select_candidate(cs)
    assert sel["chosen"] == "PGS000001"
    failed = {r["id"]: r["failed"] for r in sel["table"]}
    assert failed["PGS000002"] == ["NOT_INSPECTED"] and failed["PGS000003"] == ["ALL_SCOREABLE"]
    assert failed["PGS000004"] == ["TAGS_HLA_REGION"] and failed["PGS000005"] == ["HAS_AUROC"]
    assert failed["PGS000006"] == failed["PGS000007"] == failed["PGS000008"] == ["DEVELOPED_IN_EUROPEAN"]
    assert pgs.select_candidate([_c(9, 3, dev={"EUR": 50})])["chosen"] == "PGS000009"


def test_no_passing_candidate_chooses_nothing(pgs):
    assert pgs.select_candidate([_c(1, 4, hla_rows=2)])["chosen"] is None


@settings(deadline=None, max_examples=60)
@given(st.permutations(list(range(8))))
def test_property_the_choice_does_not_depend_on_candidate_order(pgs, order):
    base = [_c(i, 5 + (i * 3) % 7, hla_rows=i % 2) for i in range(8)]
    assert pgs.select_candidate([base[i] for i in order])["chosen"] == pgs.select_candidate(base)["chosen"]


# --- the score from the harmonised file ------------------------------------------------------------------------------

@pytest.fixture(scope="session")
def aa(pgs):
    return pgs.load_score("PGS000023")


@pytest.fixture(scope="session")
def grs1(pgs):
    return pgs.load_score("PGS000021")


def test_a_catalogue_score_loads_its_seven_scoreable_rows_with_both_builds(aa):
    assert aa.n_expected == 7 and len(aa.model.panel()) == 7
    for e in aa.model.panel().values():
        assert e["chrom"] and e["GRCh37"] and e["GRCh38"] and e["ref"] and e["effect"] in [e["ref"], *e["alts"]]


def test_known_answer_for_the_chosen_score_from_its_printed_file(pgs):
    """PGS004174_hmPOS_GRCh37.txt.gz (retrieved 2026-12-06): 49 rows, effect_weight (a LASSO beta) sums to -0.09794821, 39 of them negative,
    first row rs6679677 effect C weight -0.002411079961795. Computed from the file with awk, not with this code."""
    sc = pgs.load_score("PGS004174")
    w = [v.weight for v in sc.model.variants]
    assert len(w) == 49 and sum(1 for x in w if x < 0) == 39 and sum(w) == pytest.approx(-0.09794821, abs=1e-8)
    assert (sc.model.variants[0].rsid, sc.model.variants[0].effect, sc.model.variants[0].weight) == ("rs6679677", "C", -0.002411079961795)
    assert sc.row_reasons == {} and len(sc.model.panel()) == 49


def test_the_scoring_file_is_pinned_by_sha256(pgs, aa):
    assert len(aa.meta["files"]["GRCh37"]["sha256"]) == 64
    bad = copy.deepcopy(aa.meta)
    bad["files"]["GRCh37"]["sha256"] = "0" * 64
    with pytest.raises(pgs.ScoringFileIntegrityError):
        pgs.load_score("PGS000023", meta_override=bad)


def test_the_catalogue_score_for_the_oram_paper_is_refused_for_its_hla_rows(pgs, grs1, oram):
    """GRS1 / PGS000021: 25 of 33 rows are scoreable, so coverage can never exceed 0.758 and the stated threshold (0.9) refuses it."""
    assert grs1.n_expected == 33 and len(grs1.model.panel()) == 25
    r = oram.score(grs1.model, {k: 1 for k in grs1.model.panel()})
    assert r.status == "REFUSED_COVERAGE" and r.coverage == pytest.approx(25 / 33)
    assert len([m for m in r.missing if m.startswith("row")]) == 8
    assert set(grs1.row_reasons.values()) == {"HLA_IMPUTED_NOT_A_NUCLEOTIDE"}


def person(pgs, score, dosage, path, fmt="vcf", build=38, flipped=False, drop=()):
    from dbr_testkit import load
    Y = load("dbr_synthetic")
    panel = {k: v for k, v in score.model.panel().items() if k not in drop}
    return Y.write_genome(path, [panel], Y.person_alleles([panel], {k: dosage for k in panel}), fmt, build, flipped)


def call(pgs, genotype, score, path):
    parsed = genotype.parse_genotype_file(path)
    vc = genotype.call_panel(parsed, score.model.panel(), assume_reference_if_absent=parsed.kind == "vcf")
    return vc


def test_known_answer_score_is_the_sum_of_the_published_weights(pgs, genotype, oram, aa, tmp_path):
    """Two copies of every effect allele gives 2 x the sum of the seven effect_weights printed in PGS000023_hmPOS_GRCh37.txt.gz."""
    w = [v.weight for v in aa.model.variants]
    assert w == pytest.approx(PRINTED)
    f = person(pgs, aa, 2, tmp_path / "g.vcf")
    r = pgs.score_from_calls(aa, call(pgs, genotype, aa, f))
    assert r.status == "SCORED" and r.known == pytest.approx(2 * sum(PRINTED)) and r.coverage == 1.0


@pytest.mark.parametrize("fmt,build,flipped", [("vcf", 37, False), ("vcf", 38, False), ("vcf", 38, True), ("23andme", 37, False), ("23andme", 38, False)])
def test_same_person_same_score_on_either_build_and_strand_for_vcf_and_forward_arrays(pgs, genotype, aa, tmp_path, fmt, build, flipped):
    f = person(pgs, aa, 1, tmp_path / f"b.{'vcf' if fmt == 'vcf' else 'txt'}", fmt, build, flipped)
    r = pgs.score_from_calls(aa, call(pgs, genotype, aa, f))
    assert r.status == "SCORED" and r.known == pytest.approx(sum(PRINTED))


@pytest.mark.parametrize("flipped", [False, True])
def test_a_homozygous_array_call_at_the_palindromic_variant_is_ambiguous_on_either_strand_and_counted_missing(pgs, genotype, aa, tmp_path, flipped):
    """rs689 has alleles A/G/T and the effect allele T: an array call TT could be AA on the other strand, so it is counted missing, not guessed.
    (A VCF carries REF and resolves it; a heterozygous array call is the same on both strands.)"""
    f = person(pgs, aa, 2, tmp_path / "hom.txt", "23andme", 37, flipped)
    r = pgs.score_from_calls(aa, call(pgs, genotype, aa, f))
    assert r.status == "REFUSED_COVERAGE" and r.missing == ["rs689"] and r.detail["call_status"]["rs689"] == "ambiguous_strand"


def test_the_prs_skill_is_an_independent_oracle_on_the_forward_strand_and_wrong_when_flipped(pgs, genotype, aa, tmp_path):
    """gwas-prs matches by rsID string only: right on forward-strand arrays, wrong on opposite-strand ones. This skill handles both."""
    spec = importlib.util.spec_from_file_location("gwas_prs_oracle", ROOT / "skills" / "gwas-prs" / "gwas_prs.py")
    gp = importlib.util.module_from_spec(spec)
    sys.modules["gwas_prs_oracle"] = gp
    spec.loader.exec_module(gp)
    rows = [{"rsid": v.rsid, "effect_allele": v.effect, "effect_weight": v.weight} for v in aa.model.variants]
    for flipped in (False, True):
        f = person(pgs, aa, 1, tmp_path / f"o{flipped}.txt", "23andme", 37, flipped)
        _, _, gt = gp.load_genotypes(f)
        theirs = gp.calculate_prs(gt, rows)["raw_score"]
        mine = pgs.score_from_calls(aa, call(pgs, genotype, aa, f))
        if not flipped:
            assert theirs == pytest.approx(mine.known) == pytest.approx(sum(PRINTED))
        else:
            assert theirs == pytest.approx(0.403)                        # only the palindromic rs689 still matches: every other allele is read as the wrong one
            assert mine.known == pytest.approx(sum(PRINTED))             # strand resolved, same person, same score


def test_coverage_counts_found_against_expected_and_refuses_below_the_threshold(pgs, genotype, aa, tmp_path):
    f = person(pgs, aa, 1, tmp_path / "m.txt", "23andme", 37, drop=[list(aa.model.panel())[0]])
    r = pgs.score_from_calls(aa, call(pgs, genotype, aa, f))
    assert r.status == "REFUSED_COVERAGE" and r.n_observed == 6 and r.n_expected == 7 and r.coverage == pytest.approx(6 / 7)
    assert r.missing == [list(aa.model.panel())[0]] and r.known is None


def test_a_vcf_site_that_is_absent_is_not_found_and_is_not_assumed_reference(pgs, genotype, aa, tmp_path):
    """A variants-only exome VCF cannot tell reference from not sequenced; the site is counted missing, never silently 0."""
    drop = [list(aa.model.panel())[0]]
    f = person(pgs, aa, 1, tmp_path / "x.vcf", drop=drop)
    r = pgs.score_from_calls(aa, call(pgs, genotype, aa, f))
    assert r.status == "REFUSED_COVERAGE" and r.missing == drop
    assert r.detail["call_status"][drop[0]] == "assumed_reference"


# --- no reference distribution: no percentile ---------------------------------------------------------------------------

def test_no_percentile_when_the_catalogue_has_no_reference_distribution(pgs, cands):
    d = pgs.reference_distribution(cands, "PGS000023")
    assert d["available"] is False and "175" in d["reason"] and "no score distribution" in d["reason"].lower()


def test_a_distribution_metric_in_the_catalogue_is_surfaced_not_ignored(pgs, cands):
    c = copy.deepcopy(cands)
    c["candidates"][0]["performance"]["distribution_metrics"] = ["PGS mean (controls)"]
    d = pgs.reference_distribution(c, c["candidates"][0]["id"])
    assert d["available"] is True and d["metrics"] == ["PGS mean (controls)"]


# --- inside the pipeline ---------------------------------------------------------------------------------------------

def _run(pipeline, clinical, tmp_path, name="synthetic_t1d_high.vcf", anc="EUR"):
    from dbr_testkit import SKILL_DIR
    return pipeline.run(SKILL_DIR / "examples" / name, tmp_path / "o", clinical=clinical.Clinical(), self_reported_ancestry=anc, label="x")


def test_pipeline_scores_the_chosen_catalogue_score_for_a_european_demo_genome(pipeline, clinical, tmp_path):
    d = _run(pipeline, clinical, tmp_path)["t1d_pgs"]
    assert d["selection"]["chosen"] == "PGS004174" and d["score_meta"]["pgs_id"] == "PGS004174"
    s = d["score"]
    assert s["status"] == "SCORED" and (s["n_observed"], s["n_expected"]) == (49, 49) and s["known"] is not None
    assert d["percentile"]["available"] is False
    assert d["cutoffs"]["applied"] is False and d["cutoffs"]["t1d"] == 0.28 and d["cutoffs"]["t2d"] == 0.234
    assert d["gate"]["verdict"] == "REPORT"


def test_pipeline_abstains_for_a_non_european_person_and_shows_no_number(pipeline, clinical, tmp_path):
    d = _run(pipeline, clinical, tmp_path, anc="AFR")["t1d_pgs"]
    assert d["gate"]["verdict"] == "ABSTAIN" and d["score"]["status"] == "ABSTAIN" and d["score"]["known"] is None
    assert "validated" in (tmp_path / "o" / "report.md").read_text().lower()


def test_pipeline_refuses_an_array_that_lacks_the_variants(pipeline, clinical, tmp_path, genotype):
    f = tmp_path / "bare.txt"
    f.write_text("# We are using reference human assembly build 37.\n# rsid\tchromosome\tposition\tgenotype\nrs1\t1\t5\tAA\n")
    d = pipeline.run(f, tmp_path / "o", clinical=clinical.Clinical(), self_reported_ancestry="EUR")["t1d_pgs"]
    assert d["score"]["status"] == "REFUSED_COVERAGE" and d["score"]["n_observed"] == 0 and len(d["score"]["missing"]) == 49


def test_report_lists_candidates_choice_coverage_licence_and_the_missing_percentile(pipeline, clinical, tmp_path):
    _run(pipeline, clinical, tmp_path)
    md = (tmp_path / "o" / "report.md").read_text()
    for needle in ("PGS004174", "PGS000023", "PGS000021", "t1d_4", "AA_GRS", "GRS1", "49 of 49", "DEVELOPED_IN_EUROPEAN", "no reference distribution", "should be cited appropriately", "MONDO_0005147"):
        assert needle in md, needle
    tsv = (tmp_path / "o" / "tables" / "pgs_candidates.tsv").read_text().splitlines()
    assert len(tsv) == 35 and tsv[0].startswith("pgs_id\tname\tvariants")
    assert "tables/pgs_candidates.tsv" in (tmp_path / "o" / "reproducibility" / "checksums.sha256").read_text()
    assert json.loads((tmp_path / "o" / "result.json").read_text())["data"]["t1d_pgs"]["selection"]["chosen"] == "PGS004174"

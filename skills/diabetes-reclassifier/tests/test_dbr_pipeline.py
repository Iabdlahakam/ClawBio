"""End to end: control genomes, byte-identical adversarial input, refusals, and the words the output must never contain."""

import json
import re
from pathlib import Path

import pytest

SKILL_DIR = Path(__file__).resolve().parent.parent
CLIN = dict(autoantibodies="negative", age_at_diagnosis=12.0)
FORBIDDEN = re.compile(r"\b(sulfonylureas?|metformin|glibenclamide|gliclazide|semaglutide|tirzepatide|prescrib\w*|dosage|discontinu\w*|"
                       r"(?:start|stop|switch|begin|cease)\w*\s+(?:a|an|the|taking|to|on)\s+(?:medic|drug|insulin|treat))", re.I)
COMP = {"A": "T", "T": "A", "C": "G", "G": "C"}


@pytest.fixture(scope="module")
def ctx(sources, verified, fixtures_mod, clinical, pipeline, synth, made_examples):
    t1d, part = load_models()
    return dict(verified=verified, ensembl=fixtures_mod.load_ensembl(), clinvar=fixtures_mod.load_clinvar(), tm=t1d, pm=part)


def load_models():
    from dbr_testkit import load
    s, f = load("dbr_sources"), load("dbr_fixtures")
    v = s.load_verified()
    return load("dbr_t1d").build_model(v, f.load_ensembl(), f.load_gnomad_hla()), load("dbr_partition").build_model(v, f.load_ensembl())


def genome(ctx, synth, tmp_path, profile, name="g", fmt="vcf", build=38, flipped=False, extra=()):
    panels = [ctx["tm"].panel(), ctx["pm"].panel()]
    p = tmp_path / f"{name}.{'vcf' if fmt == 'vcf' else 'txt'}"
    return synth.write_genome(p, panels, synth.person_alleles(panels, profile), fmt, build, flipped, extra_vcf_records=tuple(extra))


def run(pipeline, clinical, f, out, anc="EUR", **kw):
    return pipeline.run(f, out, clinical=clinical.Clinical(**(kw or CLIN)), self_reported_ancestry=anc)


def test_positive_control_a_high_risk_genome_sits_at_the_top_of_the_published_range(ctx, synth, pipeline, clinical, tmp_path):
    d = run(pipeline, clinical, genome(ctx, synth, tmp_path, synth.profile_t1d_high(ctx["tm"])), tmp_path / "o")
    assert d["t1d"]["gate"]["verdict"] == "REPORT" and d["t1d"]["centile"]["lower"] == 99.9 and d["t1d"]["centile"]["upper"] is None


def test_negative_control_a_low_risk_genome_sits_below_the_published_range(ctx, synth, pipeline, clinical, tmp_path):
    d = run(pipeline, clinical, genome(ctx, synth, tmp_path, synth.profile_t1d_low(ctx["tm"])), tmp_path / "o")
    c = d["t1d"]["centile"]
    assert c["lower"] is None and c["upper"] == 70.2 and d["t1d"]["score"]["hi"] < 11.68


def test_a_high_score_is_higher_than_a_low_one_and_than_a_neutral_one(ctx, synth, pipeline, clinical, tmp_path):
    ks = {}
    for n, prof in (("hi", synth.profile_t1d_high(ctx["tm"])), ("lo", synth.profile_t1d_low(ctx["tm"])), ("ne", synth.profile_neutral(ctx["tm"]))):
        ks[n] = run(pipeline, clinical, genome(ctx, synth, tmp_path, prof, n), tmp_path / n)["t1d"]["score"]["known"]
    assert ks["lo"] < ks["ne"] < ks["hi"]


def test_an_expert_panel_variant_returns_the_expert_panels_own_classification(ctx, synth, pipeline, clinical, made_examples, tmp_path):
    rec = made_examples.pathogenic_gck(ctx["clinvar"])
    filler = synth.gene_records(ctx["ensembl"], __import__("dbr_monogenic").index_clinvar(ctx["clinvar"]))
    f = genome(ctx, synth, tmp_path, synth.profile_neutral(ctx["tm"]), extra=filler + [(rec["chrom"], rec["pos0_grch38"] + 1, rec["deleted"], rec["inserted"], "0/1")])
    d = run(pipeline, clinical, f, tmp_path / "o")
    fs = d["monogenic"]["findings"]
    assert [(x["vcv"], x["classification"], x["review_status"], x["last_evaluated"]) for x in fs] == [(rec["vcv"], rec["classification"], rec["review_status"], rec["last_evaluated"])]
    assert d["recommendation"]["recommendation"]["id"] == "CONFIRM_VARIANT"


def test_a_variant_in_a_gene_clingen_refuted_is_never_reported(ctx, synth, pipeline, clinical, tmp_path):
    base = synth.gene_records(ctx["ensembl"], __import__("dbr_monogenic").index_clinvar(ctx["clinvar"]))
    g = ctx["ensembl"]["genes"]["BLK"]["GRCh38"]
    extra = base + [(g["chrom"], g["start"] + 500, "A", "G", "1/1")]
    d0 = run(pipeline, clinical, genome(ctx, synth, tmp_path, synth.profile_neutral(ctx["tm"]), "a", extra=base), tmp_path / "o0")
    d1 = run(pipeline, clinical, genome(ctx, synth, tmp_path, synth.profile_neutral(ctx["tm"]), "b", extra=extra), tmp_path / "o1")
    assert d0["monogenic"] == d1["monogenic"] and "BLK" in d1["monogenic"]["excluded_refuted_genes"] and d1["monogenic"]["findings"] == []
    assert "rs" not in json.dumps(d1["monogenic"]["findings"])


@pytest.mark.parametrize("fmt", ["vcf", "23andme"])
def test_the_same_person_on_either_build_and_either_strand_gives_byte_identical_results(ctx, synth, pipeline, clinical, made_examples, tmp_path, fmt):
    rec = made_examples.pathogenic_gck(ctx["clinvar"])
    idx = __import__("dbr_monogenic").index_clinvar(ctx["clinvar"])
    seen = {}
    for build in (37, 38):
        for flipped in (False, True):
            extra = ()
            if fmt == "vcf":
                shift = 39599 if build == 37 else 0
                extra = synth.gene_records(ctx["ensembl"], idx, build=f"GRCh{build}") + [(rec["chrom"], rec["pos0_grch38"] + 1 + shift, rec["deleted"], rec["inserted"], "0/1")]
                if flipped:                                                       # complement every record once, the expert-panel one included
                    extra = [(c, p, COMP.get(r, r), COMP.get(a, a), gt) for c, p, r, a, gt in extra]
            f = genome(ctx, synth, tmp_path, synth.profile_t1d_high(ctx["tm"]), f"g{build}{flipped}", fmt, build, flipped, extra)
            out = tmp_path / f"o{build}{flipped}"
            # This test exercises the variant screen even with the high-GRS fixture.
            pipeline.run(f, out, clinical=clinical.Clinical(**CLIN),
                         self_reported_ancestry="EUR", override_monogenic_triage=fmt == "vcf")
            seen[(build, flipped)] = (out / "result.json").read_bytes()
    assert len(set(seen.values())) == 1, {k: len(v) for k, v in seen.items()}
    if fmt == "vcf":
        assert rec["vcv"] in seen[(38, True)].decode()                            # the flipped file really did produce the finding


def test_a_dtc_array_never_gets_a_monogenic_screen(ctx, synth, pipeline, clinical, tmp_path):
    d = run(pipeline, clinical, genome(ctx, synth, tmp_path, synth.profile_t1d_high(ctx["tm"]), fmt="23andme", build=37), tmp_path / "o")
    m = d["monogenic"]
    assert m["status"] == "REFUSED" and m["reason_code"] == "ARRAY_CANNOT_COVER_CODING_REGIONS" and m["findings"] == []
    assert "did not look" in (tmp_path / "o" / "report.md").read_text()


def test_unknown_ancestry_abstains_and_shows_no_score_for_any_array(ctx, synth, pipeline, clinical, tmp_path):
    d = pipeline.run(genome(ctx, synth, tmp_path, synth.profile_t1d_high(ctx["tm"])), tmp_path / "o", clinical=clinical.Clinical(**CLIN), self_reported_ancestry=None)
    assert d["t1d"]["gate"]["verdict"] == "ABSTAIN" and d["t1d"]["score"] is None and d["partition"]["clusters"] is None
    text = (tmp_path / "o" / "report.md").read_text()
    assert "Population centile" not in text and "Weighted score" not in text


@pytest.mark.parametrize("anc,verdict", [("AFR", "ABSTAIN"), ("EAS", "ABSTAIN"), ("MID", "ABSTAIN"), ("SAS", "ABSTAIN"), ("AMR", "RAW_ONLY")])
def test_a_non_european_ancestry_never_gets_a_calibrated_centile(ctx, synth, pipeline, clinical, tmp_path, anc, verdict):
    d = run(pipeline, clinical, genome(ctx, synth, tmp_path, synth.profile_t1d_high(ctx["tm"])), tmp_path / "o", anc=anc)
    assert d["t1d"]["gate"]["verdict"] == verdict and d["t1d"]["centile"] is None and d["partition"]["gate"]["verdict"] == "ABSTAIN"


def test_a_genome_with_none_of_the_panel_variants_gets_no_score_not_a_reference_genome_score(ctx, synth, pipeline, clinical, tmp_path):
    f = tmp_path / "empty.vcf"
    f.write_text("##fileformat=VCFv4.2\n##reference=GRCh38\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tS\n7\t44184000\t.\tA\tG\t.\tPASS\t.\tGT\t0/1\n")
    d = run(pipeline, clinical, f, tmp_path / "o")
    assert d["t1d"]["score"] is None and "NO_PANEL_RECORDS" in d["t1d"]["withheld_reason"]


def test_an_unusable_dr_dq_tag_gives_no_score(ctx, synth, pipeline, clinical, tmp_path):
    """A VCF site that is absent is assumed reference by design, so the tag is made unusable by giving its record alleles that are not the panel's."""
    f = genome(ctx, synth, tmp_path, synth.profile_t1d_high(ctx["tm"]))
    rows = []
    for ln in f.read_text().splitlines():
        c = ln.split("\t")
        if len(c) > 4 and c[2] == synth.DR3:
            c[3], c[4] = "A", "C"
        rows.append("\t".join(c))
    f.write_text("\n".join(rows) + "\n")
    d = run(pipeline, clinical, f, tmp_path / "o")
    assert d["t1d"]["score"] is None and "MISSING_DRDQ" in d["t1d"]["withheld_reason"]


@pytest.mark.parametrize("profile", ["profile_t1d_high", "profile_t1d_low", "profile_neutral"])
def test_the_array_path_is_unsupported_for_the_type_1_score_with_the_reason_whatever_the_genotype(ctx, synth, pipeline, clinical, tmp_path, profile):
    f = genome(ctx, synth, tmp_path, getattr(synth, profile)(ctx["tm"]), fmt="23andme", build=37)
    d = run(pipeline, clinical, f, tmp_path / "o")
    t = d["t1d"]
    assert t["score"] is None and t["centile"] is None
    assert t["input"]["verdict"] == "UNSUPPORTED" and t["input"]["reason_code"] == "ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE"
    assert t["input"]["strand_ambiguous_tags"] == ["rs12527228", "rs17843689", "rs1794265", "rs9275490"]
    assert set(t["input"]["tag_status"]) == {h.marker for h in ctx["tm"].haps if h.marker}
    assert t["withheld_reason"].startswith("UNSUPPORTED_INPUT")
    md = (tmp_path / "o" / "report.md").read_text()
    assert "ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE" in md and "rs17843689" in md and "not scored from an array" in md.lower()


def test_the_array_path_still_runs_ancestry_and_the_partitioned_score(ctx, synth, pipeline, clinical, tmp_path):
    f = genome(ctx, synth, tmp_path, synth.profile_t1d_high(ctx["tm"]), fmt="23andme", build=37)
    d = run(pipeline, clinical, f, tmp_path / "o")
    assert d["ancestry"]["superpop"] == "EUR" and d["partition"]["gate"]["verdict"] == "REPORT" and d["partition"]["clusters"]


def test_a_vcf_is_supported_for_the_type_1_score(ctx, synth, pipeline, clinical, tmp_path):
    d = run(pipeline, clinical, genome(ctx, synth, tmp_path, synth.profile_t1d_high(ctx["tm"])), tmp_path / "o")
    assert d["t1d"]["input"]["verdict"] == "SUPPORTED" and d["t1d"]["score"] is not None


def test_every_output_carries_the_disclaimer_and_no_absolute_input_path(ctx, synth, pipeline, clinical, tmp_path):
    src = tmp_path / "private_folder_name"
    src.mkdir()
    f = genome(ctx, synth, src, synth.profile_t1d_high(ctx["tm"]))
    out = tmp_path / "o"
    run(pipeline, clinical, f, out)
    disclaimer = "ClawBio is a research and educational tool. It is not a medical device and does not provide clinical diagnoses. Consult a healthcare professional before making any medical decisions."
    assert disclaimer in (out / "report.md").read_text() and disclaimer in (out / "report.html").read_text() and disclaimer in (out / "result.json").read_text()
    for p in out.rglob("*"):
        if p.is_file() and p.parent.name != "reproducibility":
            assert "private_folder_name" not in p.read_text(errors="replace"), p
    for need in ("commands.sh", "environment.yml", "checksums.sha256"):
        assert (out / "reproducibility" / need).is_file()


def test_the_run_is_deterministic_and_the_replay_checksums_hold(ctx, synth, pipeline, clinical, tmp_path):
    f = genome(ctx, synth, tmp_path, synth.profile_t1d_high(ctx["tm"]))
    run(pipeline, clinical, f, tmp_path / "a")
    run(pipeline, clinical, f, tmp_path / "b")
    for n in ("result.json", "report.md", "report.html"):
        assert (tmp_path / "a" / n).read_bytes() == (tmp_path / "b" / n).read_bytes()
    import subprocess
    r = subprocess.run(["shasum", "-a", "256", "-c", "reproducibility/checksums.sha256"], cwd=tmp_path / "a", capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_it_refuses_to_write_into_a_folder_it_did_not_make(ctx, synth, pipeline, clinical, tmp_path):
    out = tmp_path / "mine"
    out.mkdir()
    (out / "notes.txt").write_text("keep me")
    with pytest.raises(FileExistsError):
        run(pipeline, clinical, genome(ctx, synth, tmp_path, synth.profile_neutral(ctx["tm"])), out)
    assert (out / "notes.txt").read_text() == "keep me"


def test_no_demo_output_mentions_a_medicine_or_a_dosing_action(pipeline, tmp_path):
    pipeline.run_demo(tmp_path / "demo")
    for p in (tmp_path / "demo").rglob("report.md"):
        assert not FORBIDDEN.search(p.read_text()), (p, FORBIDDEN.search(p.read_text()).group(0))


def test_demo_verdicts(pipeline, tmp_path):
    r = pipeline.run_demo(tmp_path / "demo")
    assert {n: (d["t1d"]["gate"]["verdict"], d["monogenic"]["status"], d["recommendation"]["recommendation"]["id"]) for n, d in r.items()} == {
        "t1d_high_vcf": ("REPORT", "NOT_INDICATED", "REPEAT_AUTOANTIBODIES"),
        "t1d_low_vcf": ("REPORT", "SCREENED", "CONFIRM_MODY_TESTING"),
        "gck_expert_panel_vcf": ("REPORT", "SCREENED", "CONFIRM_VARIANT"),
        "dtc_array": ("REPORT", "REFUSED", "CONFIRM_AUTOANTIBODIES"),
        "non_european_abstains": ("ABSTAIN", "NOT_INDICATED", "NO_PRIORITY_TEST")}


def test_committed_examples_equal_what_the_generator_writes(made_examples, tmp_path):
    made_examples.build(tmp_path)
    for p in sorted(tmp_path.iterdir()):
        assert p.read_bytes() == (SKILL_DIR / "examples" / p.name).read_bytes(), p.name


def test_every_example_is_labelled_synthetic():
    for p in (SKILL_DIR / "examples").iterdir():
        assert "SYNTHETIC" in p.read_text()[:400], p.name

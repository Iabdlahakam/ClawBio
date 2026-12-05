"""End to end: byte-identical outputs across build and strand, refusal paths, reports, reproducibility replay."""

import json
import os
import re
import shutil
import subprocess
import sys

import pytest

from glp1_testkit import COORDS, NO_EFFECT, REPO_ROOT, SKILL_DIR, flip, write_23andme, write_vcf

PERSON = {"rs10305420": "CT", "rs1800437": "CG", "rs11760106": "GT", "rs9357296": "AG", "rs6923761": "GA", "rs140226575": "GG"}
CHURCH = REPO_ROOT / "skills" / "genome-compare" / "data" / "george_church_23andme.txt.gz"


def go(pipeline, tmp_path, genos, name="o", build=37, flipped=False, writer="23andme", **kw):
    if writer == "vcf":
        src = write_vcf(tmp_path / f"{name}.vcf", genos, build=build, flipped=flipped, with_ids=kw.pop("with_ids", True))
    else:
        src = write_23andme(tmp_path / "input_genome.txt" if name == "o" else tmp_path / f"{name}.txt", genos, build=build, flipped=flipped)
    out = tmp_path / f"out_{name}_{build}_{flipped}_{writer}"
    args = dict(person=pipeline.Person(age=52, sex="F", bmi=35.1, diabetes=True, drug="tirzepatide"), self_reported_ancestry="EUR")
    args.update(kw)
    res = pipeline.run(src, out, **args)
    return res, out


def read(out, name):
    return (out / name).read_bytes()


@pytest.mark.parametrize("writer,build,flipped", [("23andme", 37, True), ("23andme", 38, False), ("23andme", 38, True),
                                                  ("vcf", 37, False), ("vcf", 38, False), ("vcf", 38, True)])
def test_same_individual_gives_byte_identical_outputs(pipeline, tmp_path, writer, build, flipped):
    _, base = go(pipeline, tmp_path, PERSON, name="base", build=37, flipped=False)
    _, other = go(pipeline, tmp_path, PERSON, name="alt", build=build, flipped=flipped, writer=writer)
    for f in ("result.json", "report.md", "report.html"):
        assert read(base, f) == read(other, f), f


def test_outputs_do_not_leak_the_input_path_or_name(pipeline, tmp_path):
    _, out = go(pipeline, tmp_path, PERSON)
    for f in ("result.json", "report.md", "report.html"):
        text = (out / f).read_text()
        assert str(tmp_path) not in text and "input_genome" not in text
    qc = json.loads((out / "input_qc.json").read_text())
    assert qc["input_file"] == "input_genome.txt" and qc["build"] == "GRCh37" and qc["format"] == "23andme"
    assert qc["input_sha256"] and "strand_flipped" in qc


def test_known_person_end_to_end(pipeline, tmp_path):
    res, _ = go(pipeline, tmp_path, PERSON)
    w = res["outcomes"]["weight"]
    assert w["verdict"] == "REPORT" and (w["estimate"]["point"], w["estimate"]["lo"], w["estimate"]["hi"]) == pytest.approx((-0.76, -1.27, -0.34))
    h = res["outcomes"]["hba1c"]          # rs6923761 GA = 1 A allele, rs140226575 GG = 0
    assert (h["estimate"]["point"], h["estimate"]["lo"], h["estimate"]["hi"]) == pytest.approx((0.08, 0.04, 0.12))
    for k in ("nausea", "vomiting"):
        assert res["outcomes"][k]["verdict"] == "RAW_ONLY"


def test_negative_control_genome_returns_baseline(pipeline, tmp_path):
    res, _ = go(pipeline, tmp_path, NO_EFFECT, drug="semaglutide") if False else go(
        pipeline, tmp_path, NO_EFFECT, person=pipeline.Person(age=52, sex="F", bmi=35.1, diabetes=True, drug="semaglutide"))
    for k, base in (("weight", 0.0), ("hba1c", 0.0), ("nausea", 1.0), ("vomiting", 1.0)):
        o = res["outcomes"][k]
        assert o["verdict"] == "REPORT" and o["estimate"]["baseline"] and o["estimate"]["point"] == base


def test_homozygous_ambiguous_variant_is_refused_end_to_end(pipeline, tmp_path):
    res, out = go(pipeline, tmp_path, dict(NO_EFFECT))        # rs1800437 GG: strand-ambiguous
    v = res["outcomes"]["vomiting"]
    assert v["verdict"] == "RAW_ONLY" and "STRAND_AMBIGUOUS" in v["reason_codes"] and v["estimate"] is None
    assert res["outcomes"]["weight"]["verdict"] == "REPORT"       # other outcomes unaffected


def test_ancestry_far_from_discovery_gives_no_number_end_to_end(pipeline, tmp_path):
    res, _ = go(pipeline, tmp_path, PERSON, self_reported_ancestry="EAS")
    assert all(o["estimate"] is None for o in res["outcomes"].values())
    assert res["outcomes"]["hba1c"]["verdict"] == "ABSTAIN"


def test_missing_variant_is_listed_with_its_proxy_and_r2_and_never_silently_imputed(pipeline, tmp_path):
    g = {k: v for k, v in PERSON.items() if k != "rs10305420"}
    res, out = go(pipeline, tmp_path, g)
    w = res["outcomes"]["weight"]
    assert w["estimate"] is None and w["verdict"] == "ABSTAIN"
    cands = w["contributors"][0]["proxy_candidates"]
    assert [(c["tag_rsid"], c["r2"], c["used"]) for c in cands] == [("rs9357296", 0.75, False), ("rs11760106", 0.57, False)]
    md = (out / "report.md").read_text()
    assert "rs9357296" in md and "0.75" in md and "proxy" in md.lower()


def test_report_has_disclaimer_context_grade_and_ancestry_source(pipeline, tmp_path):
    from clawbio.common.report import DISCLAIMER
    _, out = go(pipeline, tmp_path, PERSON)
    for f in ("report.md", "report.html"):
        t = (out / f).read_text()
        assert DISCLAIMER in t or DISCLAIMER.replace("'", "&#x27;") in t
        assert "CONFLICTING" in t and "GWAS_SIGNIFICANT" in t
    md = (out / "report.md").read_text()
    assert "self-report" in md.lower()                              # ancestry method is stated
    ctx = md.split("## Clinical context")[1].split("\n## ")[0]
    for token in ("52", "tirzepatide", "35.1", "larger"):
        assert token in ctx
    assert md.index("## Clinical context") < md.index("## Genetic estimates") or md.index("## Genetic estimates") < md.index("## Clinical context")
    assert "not a measure of drug response" in md.lower()          # allele frequency is labelled as population context only


def test_report_makes_no_treatment_recommendation(pipeline, tmp_path):
    _, out = go(pipeline, tmp_path, PERSON)
    t = (out / "report.md").read_text().lower()
    for phrase in ("you should", "we recommend", "recommended dose", "switch to", "start taking", "stop taking"):
        assert phrase not in t
    assert "not a treatment recommendation" in t


def test_every_quote_printed_in_the_report_resolves_in_a_saved_source(pipeline, sources, tmp_path):
    _, out = go(pipeline, tmp_path, PERSON)
    texts = sources.load_source_texts(sources.load_curation())
    blob = " ".join(texts.values())
    quotes = re.findall(r"> “(.+?)”", (out / "report.md").read_text())
    assert len(quotes) >= 6
    for q in quotes:
        assert sources.normalise(q) in blob, q


def test_result_json_is_stable_and_has_the_envelope(pipeline, tmp_path):
    _, out = go(pipeline, tmp_path, PERSON)
    r = json.loads(read(out, "result.json"))
    assert r["skill"] == "glp1-response" and "summary" in r and "data" in r
    assert "completed_at" not in r and "input_checksum" not in r        # these differ run to run / strand to strand


def test_reproducibility_bundle_replays_and_verifies_checksums(pipeline, tmp_path):
    _, out = go(pipeline, tmp_path, PERSON)
    repro = out / "reproducibility"
    assert {"commands.sh", "environment.yml", "checksums.sha256"} <= {p.name for p in repro.iterdir()}
    copy = tmp_path / "copy"
    shutil.copytree(out, copy)
    for f in ("report.md", "report.html", "result.json"):
        (copy / f).unlink()
    env = dict(os.environ, CLAWBIO_ROOT=str(REPO_ROOT), PYTHON=sys.executable)
    r = subprocess.run(["bash", str(copy / "reproducibility" / "commands.sh")], capture_output=True, text=True, env=env, cwd=tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "OK" in r.stdout
    sums = (out / "reproducibility" / "checksums.sha256").read_text().strip().splitlines()
    assert sums
    import hashlib
    for line in sums:
        digest, label = line.split("  ", 1)
        assert hashlib.sha256((copy / label).read_bytes()).hexdigest() == digest, label


def test_replay_fails_loudly_if_an_output_differs(pipeline, tmp_path):
    _, out = go(pipeline, tmp_path, PERSON)
    sums = out / "reproducibility" / "checksums.sha256"
    sums.write_text(sums.read_text().replace(sums.read_text()[:8], "deadbeef", 1))
    env = dict(os.environ, CLAWBIO_ROOT=str(REPO_ROOT), PYTHON=sys.executable)
    r = subprocess.run(["bash", str(out / "reproducibility" / "commands.sh")], capture_output=True, text=True, env=env, cwd=tmp_path)
    assert r.returncode != 0


def test_unreadable_input_exits_nonzero(pipeline, tmp_path):
    bad = tmp_path / "bad.txt"
    bad.write_text("not a genome\n")
    assert pipeline.main(["--input", str(bad), "--output", str(tmp_path / "x")]) == 2


def test_missing_input_without_demo_is_a_usage_error(pipeline, tmp_path):
    with pytest.raises(SystemExit):
        pipeline.main(["--output", str(tmp_path / "x")])


def test_existing_output_directory_with_other_files_is_not_clobbered(pipeline, tmp_path):
    out = tmp_path / "keep"
    out.mkdir()
    (out / "mine.txt").write_text("x")
    src = write_23andme(tmp_path / "g.txt", PERSON)
    with pytest.raises(FileExistsError):
        pipeline.run(src, out, person=pipeline.Person(), self_reported_ancestry="EUR")
    assert (out / "mine.txt").read_text() == "x"


# --- the demo ------------------------------------------------------------------------------------------------------

def test_demo_runs_three_scenarios_and_labels_synthetic_data(pipeline, tmp_path):
    out = tmp_path / "demo"
    assert pipeline.main(["--demo", "--output", str(out)]) == 0
    md = (out / "report.md").read_text()
    assert "SYNTHETIC" in md and "George Church" in md
    for sub in ("synthetic_all_six", "synthetic_missing_rs10305420", "george_church"):
        assert (out / sub / "report.md").is_file() and (out / sub / "report.html").is_file()
    all_six = json.loads((out / "synthetic_all_six" / "result.json").read_text())
    assert all(v["call_status"] == "ok" for v in all_six["data"]["variants"].values())
    church = json.loads((out / "george_church" / "result.json").read_text())["data"]
    assert church["variants"]["rs6923761"]["call_status"] == "ok"
    assert church["variants"]["rs1800437"]["call_status"] == "ok"            # het C/G resolves: dosage is strand-invariant
    for rs in ("rs10305420", "rs11760106", "rs9357296", "rs140226575"):
        assert church["variants"][rs]["call_status"] == "not_on_array"
    assert church["ancestry"]["method"] == "unknown"
    assert {o["verdict"] for k, o in church["outcomes"].items() if o["verdict"] != "NOT_APPLICABLE"} == {"ABSTAIN"}
    miss = json.loads((out / "synthetic_missing_rs10305420" / "result.json").read_text())["data"]
    assert miss["outcomes"]["weight"]["contributors"][0]["proxy_candidates"]


@pytest.mark.skipif(not CHURCH.exists(), reason="reference genome not present")
def test_church_file_is_build_36_and_matched_by_rsid(pipeline, tmp_path):
    res = pipeline.run(CHURCH, tmp_path / "ch", person=pipeline.Person(), self_reported_ancestry=None)
    qc = json.loads((tmp_path / "ch" / "input_qc.json").read_text())
    assert qc["build"] == "NCBI36" and qc["positions_verified"] is False


def test_raw_only_outcomes_print_the_published_effect_they_promise(pipeline, tmp_path):
    _, out = go(pipeline, tmp_path, PERSON)
    md = (out / "report.md").read_text()
    block = md.split("### Nausea:")[1].split("\n### ")[0]
    assert "Published per-allele effect" in block and "1.36" in block and "no CI printed" in block


def test_result_json_carries_the_rule_trace(pipeline, tmp_path):
    _, out = go(pipeline, tmp_path, PERSON)
    r = json.loads((out / "result.json").read_text())
    assert r["data"]["outcomes"]["weight"]["contributors"][0]["transfer_trace"]


def test_demo_bundle_replays_and_verifies_checksums(pipeline, tmp_path):
    """The demo writes sub-run folders with no commands.sh of their own: replaying in place must still be accepted."""
    out = tmp_path / "demo"
    assert pipeline.main(["--demo", "--output", str(out)]) == 0
    sums = (out / "reproducibility" / "checksums.sha256").read_text().strip().splitlines()
    assert any(line.endswith("george_church/result.json") for line in sums)
    for f in ("report.md", "report.html", "result.json"):
        (out / f).unlink()
    (out / "george_church" / "report.md").unlink()
    env = dict(os.environ, CLAWBIO_ROOT=str(REPO_ROOT), PYTHON=sys.executable)
    r = subprocess.run(["bash", str(out / "reproducibility" / "commands.sh")], capture_output=True, text=True, env=env, cwd=tmp_path)
    assert r.returncode == 0, r.stdout[-500:] + r.stderr[-800:]
    assert "OK: every output reproduced" in r.stdout


def test_a_foreign_folder_with_a_result_json_is_still_not_clobbered(pipeline, tmp_path):
    out = tmp_path / "foreign"
    out.mkdir()
    (out / "result.json").write_text(json.dumps({"skill": "pharmgx"}))
    src = write_23andme(tmp_path / "g.txt", PERSON)
    with pytest.raises(FileExistsError):
        pipeline.run(src, out, person=pipeline.Person(), self_reported_ancestry="EUR")

#!/usr/bin/env python3
"""diabetes_reclassifier.py: a structured diabetes reclassification from a VCF or a DTC array plus routine clinical data.

Outputs: a type 1 genetic risk score (GRS2) with an interval and a published centile bracket, a monogenic diabetes screen that
returns ClinGen Monogenic Diabetes Expert Panel classifications unchanged, partitioned polygenic scores naming a dominant
process only when intervals separate, and ONE prioritised "confirm next" recommendation. Each has an evidence grade, the ancestry
used and a transferability verdict. It abstains rather than report a score for an ancestry the source does not support.

It never diagnoses, never advises starting, stopping or changing a medicine, never screens monogenic diabetes from array data,
and never applies generic ACMG criteria.

Usage:
  uv run python clawbio.py run diabetes-reclass --input genome.vcf.gz --output out/ --autoantibodies negative --self-reported-ancestry EUR
  uv run python clawbio.py run diabetes-reclass --demo --output out/
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
REPO_ROOT = SKILL_DIR.parent.parent
for _p in (str(REPO_ROOT), str(SKILL_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import dbr_ancestry  # noqa: E402
import dbr_clinical  # noqa: E402
import dbr_fixtures  # noqa: E402
import dbr_gate  # noqa: E402
import dbr_genotype  # noqa: E402
import dbr_monogenic  # noqa: E402
import dbr_oram  # noqa: E402
import dbr_pgs  # noqa: E402
import dbr_partition  # noqa: E402
import dbr_report  # noqa: E402
import dbr_sources  # noqa: E402
import dbr_synthetic  # noqa: E402
import dbr_t1d  # noqa: E402
from clawbio.common.report import DISCLAIMER, skill_version  # noqa: E402
from clawbio.common.reproducibility import (  # noqa: E402
    ReproCommand, ReproPath, write_checksums, write_environment_yml, write_portable_commands_sh)
from clawbio.common.textio import write_text_lf_atomic  # noqa: E402

SKILL = "diabetes-reclassifier"
EXAMPLES = SKILL_DIR / "examples"
CLUSTER_LABELS = {"beta_cell": "Beta-cell", "proinsulin": "Proinsulin", "obesity": "Obesity", "lipodystrophy": "Lipodystrophy", "liver": "Liver/lipid"}
UNCONFIRMED = [
    "Ancestry for a VCF is not inferred (the ancestry panel has no coordinates to read a VCF by); give --self-reported-ancestry. Array files are inferred when 30 high-Fst markers are present.",
    "For a VCF a site that is absent is assumed homozygous reference. A variants-only VCF cannot tell 'reference' from 'not sequenced'; the number of assumed sites is in input_qc.json.",
    "Indels are matched on a trimmed representation, not left- or right-aligned against the genome: a differently spelled repeat indel can be missed. A miss is not a negative.",
    "Variants with no expert-panel record are only counted. No generic ACMG classification is attempted.",
    "The high-T1D-score threshold, the recommendation order and the dominant-process rule are design choices of this skill, not published rules.",
    "Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score comes from the PGS Catalog instead; whether the papers validated it in non-European cohorts was not checked.",
    "The choice among catalogue scores, the MHC rule inside it and the 90% coverage threshold are design choices of this skill, not published rules. With 7 variants the threshold means every one must be found.",
    "Whether an exome VCF contains the chosen score's variants was not measured (no exome target file was available): they are non-coding tag variants, so a sparse file is likely to be refused. A site absent from a VCF is counted missing, never assumed reference.",
    "A homozygous array call at a palindromic variant (rs689) cannot be placed on a strand, so it counts as missing and an array genome is often refused; a VCF carries REF and resolves it.",
    "ADA 2025 Standards full text could not be used; the recommendation rules quote ISPAD 2022 (paediatric) guidance.",
]


def _is_own_output(d: Path) -> bool:
    res = d / "result.json"
    try:
        return res.is_file() and json.loads(res.read_text()).get("skill") == SKILL
    except (ValueError, OSError):
        return False


def _prepare_output(out: Path) -> None:
    if out.exists() and any(out.iterdir()) and not _is_own_output(out):
        raise FileExistsError(f"{out} already holds files that are not a previous diabetes-reclassifier run; choose an empty directory")
    out.mkdir(parents=True, exist_ok=True)


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _dosages(calls: dict) -> dict:
    return {rsid: c.dosage for rsid, c in calls.items()}


def _t1d(verified, ensembl, gnomad, parsed, anc) -> tuple[dict, dict]:
    model = dbr_t1d.build_model(verified, ensembl, gnomad)
    vc = dbr_genotype.call_panel(parsed, model.panel(), assume_reference_if_absent=parsed.kind == "vcf")
    gate = dbr_gate.t1d_verdict(verified, anc)
    out: dict = {"gate": gate, "score": None, "centile": None, "evidence_grade": None}
    observed = sum(1 for c in vc.calls.values() if c.status == "ok")
    if gate["verdict"] == "ABSTAIN":
        out["withheld_reason"] = "Abstained: no score is computed or shown."
    elif observed == 0:
        out["withheld_reason"] = "No panel variant was observed in this file (NO_PANEL_RECORDS): a score from nothing would be an invented one."
    else:
        r = dbr_t1d.score(model, _dosages(vc.calls))
        if r.reason:
            out["withheld_reason"] = f"No score: {r.reason} {json.dumps(r.detail, sort_keys=True)}"
        else:
            out["score"] = {"known": round(r.known, 6), "lo": round(r.lo, 6), "hi": round(r.hi, 6), "drdq": round(r.drdq, 6), "complete": r.complete, "unmeasured": r.unmeasured}
            if gate["verdict"] == "REPORT":
                out["centile"] = dbr_t1d.centile_bracket(model, r.lo, r.hi)
                out["evidence_grade"] = "PUBLISHED_SCORE_CALIBRATED_IN_MATCHING_ANCESTRY"
            else:
                out["evidence_grade"] = "PUBLISHED_SCORE_UNCALIBRATED_IN_THIS_ANCESTRY"
    return out, {"calls": vc, "model": model}


def _pgs(oram_verified, anc, parsed) -> tuple[dict, object | None]:
    """Module 1: a type 1 diabetes score taken from the PGS Catalog harmonised file (dbr_pgs). Weights are the catalogue's, not curated from a paper."""
    cands = dbr_pgs.load_candidates()
    sel = dbr_pgs.select_candidate(cands["candidates"])
    gate = dbr_gate.oram_verdict(oram_verified, anc)
    oram_model = dbr_oram.build_model(oram_verified, {})
    by = {c["id"]: c for c in cands["candidates"]}
    compact = [{"pgs_id": c["id"], "name": c["name"], "variants": c["variants_number"], "hla_rows": c["hla_rows"], "scoreable_rows": c["scoreable_rows"],
                "mhc_snps": c["mhc_snps"], "dev_ancestry": c["dev_ancestry"], "dev_cohorts": c["dev_cohorts"], "eval_ancestry": c["eval_ancestry"],
                "eval_cohorts": c["eval_cohorts"], "publication": f"{c['publication']['firstauthor']} {(c['publication']['date_publication'] or '')[:4]} doi:{c['publication']['doi']}",
                "inspected": c["inspected"], "passes": t["passes"], "failed": t["failed"]} for c, t in zip(sorted(cands["candidates"], key=lambda x: x["id"]), sel["table"])]
    out: dict = {"selection": {"chosen": sel["chosen"], "reason": sel["reason"], "rules": sel["rules"], "table": sel["table"], "retrieved": cands["retrieved"],
                               "source": cands["source"], "trait": cands["trait"], "n_scores": len(cands["candidates"])},
                 "candidates": compact, "license": cands["candidates"][0]["license"], "gate": gate,
                 "published": dbr_oram.published(oram_verified),
                 "cutoffs": {"t1d": dbr_oram._val(oram_verified["cutoffs"]["t1d"]), "t2d": dbr_oram._val(oram_verified["cutoffs"]["t2d"]), "applied": False,
                             "quote": oram_verified["cutoffs"]["t1d"].get("quote"), "quote_t2d": oram_verified["cutoffs"]["t2d"].get("quote")},
                 "oram_paper_weights": {"status": oram_model.withheld_reason, "explanation": dbr_oram.withheld_explanation(oram_verified, oram_model)},
                 "sources": {k: {f: m[f] for f in ("citation", "pmid", "url", "licence", "retrieved")} for k, m in oram_verified["sources"].items()},
                 "withheld": oram_verified["withheld"]}
    if sel["chosen"] is None:
        out.update(score_meta=None, percentile={"available": False, "reason": "No catalogue score passed the selection rules."},
                   score={"status": "NO_SCORE", "reason": "NO_CANDIDATE_PASSES", "known": None, "lo": None, "hi": None, "coverage": None, "n_observed": 0, "n_expected": None,
                          "min_coverage": dbr_oram.MIN_COVERAGE, "missing": [], "missing_reasons": {}})
        out["cutoffs"]["reason"] = "No score was computed."
        return out, None
    sc = dbr_pgs.load_score(sel["chosen"])
    c = by[sel["chosen"]]
    vc = dbr_genotype.call_panel(parsed, sc.model.panel(), assume_reference_if_absent=parsed.kind == "vcf")
    r = dbr_pgs.score_from_calls(sc, vc)
    score = {"status": r.status, "reason": r.reason, "known": None, "lo": None, "hi": None, "coverage": round(r.coverage, 6), "n_observed": r.n_observed,
             "n_expected": r.n_expected, "found": r.observed, "min_coverage": dbr_oram.MIN_COVERAGE, "missing": r.missing,
             "missing_reasons": {k: r.detail["call_status"].get(k, "not_found") for k in r.missing}}
    if r.status == "SCORED":
        if gate["verdict"] == "ABSTAIN":
            score["status"], score["reason"] = "ABSTAIN", gate["reason_code"]
        else:
            score.update(known=round(r.known, 6), lo=round(r.lo, 6), hi=round(r.hi, 6))
    out["score"] = score
    out["score_meta"] = {"pgs_id": c["id"], "name": c["name"], "variants_number": c["variants_number"], "publication": c["publication"], "weight_type": c["weight_type"],
                         "dev_n": c["dev_n"], "dev_cohorts": c["dev_cohorts"], "dev_ancestry": c["dev_ancestry"], "eval_ancestry": c["eval_ancestry"],
                         "eval_cohorts": c["eval_cohorts"], "auroc": c["performance"]["auroc"], "files": {b: {"sha256": f["sha256"], "url": f["url"]} for b, f in c["files"].items()},
                         "scoring_file_retrieved": cands["retrieved"]}
    out["percentile"] = dbr_pgs.reference_distribution(cands, c["id"])
    out["cutoffs"]["reason"] = (f"The cut-offs 0.280 and 0.234 are published for the Oram 2016 30-variant score on that paper's own scale. This is {c['id']} ({c['name']}), a different score "
                                f"on the catalogue's own weight scale (weight type: {c['weight_type'] or 'not reported'}), so they are shown as published context and not applied.")
    return out, vc


def _partition(verified, ensembl, parsed, anc) -> tuple[dict, object]:
    model = dbr_partition.build_model(verified, ensembl)
    vc = dbr_genotype.call_panel(parsed, model.panel(), assume_reference_if_absent=parsed.kind == "vcf")
    gate = dbr_gate.partition_verdict(verified, anc)
    out: dict = {"gate": gate, "clusters": None, "dominant": None, "dominant_label": None, "evidence_grade": None}
    if gate["verdict"] == "REPORT" and any(c.status == "ok" for c in vc.calls.values()):
        r = dbr_partition.score(model, _dosages(vc.calls))
        out["clusters"] = [{"id": c, "label": CLUSTER_LABELS.get(c, c), "known": round(cs.known, 6), "lo": round(cs.lo, 6), "hi": round(cs.hi, 6),
                            "share_lo": round(cs.lo / cs.max_possible, 6) if cs.max_possible else None,
                            "share_hi": round(cs.hi / cs.max_possible, 6) if cs.max_possible else None, "n_variants": cs.n_variants} for c, cs in r.clusters.items()]
        out["dominant"], out["unmeasured"] = r.dominant, r.unmeasured
        out["dominant_label"] = CLUSTER_LABELS.get(r.dominant) if r.dominant else None
        out["evidence_grade"] = "PUBLISHED_WEIGHTS_EUROPEAN_DISCOVERY_DESCRIPTIVE_ONLY"
    return out, vc


def run(input_path: Path, output_dir: Path, *, clinical: dbr_clinical.Clinical | None = None, self_reported_ancestry: str | None = None,
        label: str | None = None, repro_args: list | None = None, write_repro: bool = True) -> dict:
    input_path, out = Path(input_path), Path(output_dir)
    clinical = clinical or dbr_clinical.Clinical()
    _prepare_output(out)
    verified = dbr_sources.load_verified()
    oram_verified = dbr_oram.load_verified_oram()
    ensembl, gnomad, clinvar = dbr_fixtures.load_ensembl(), dbr_fixtures.load_gnomad_hla(), dbr_fixtures.load_clinvar()

    t1d_model = dbr_t1d.build_model(verified, ensembl, gnomad)
    part_model = dbr_partition.build_model(verified, ensembl)
    pgs_cands = dbr_pgs.load_candidates()
    chosen = dbr_pgs.select_candidate(pgs_cands["candidates"])["chosen"]
    pgs_panel = dbr_pgs.load_score(chosen).model.panel() if chosen else {}
    panel_pos = {(v["chrom"], v[b]) for pnl in (t1d_model.panel(), part_model.panel(), pgs_panel) for v in pnl.values() for b in ("GRCh37", "GRCh38") if v.get(b)}
    keep = dbr_monogenic.keep_predicate(ensembl, ("GCK", "HNF1A", "HNF4A", "BLK", "KLF11", "PAX4", "APPL1"), extra=lambda c, p: (c, p) in panel_pos, clinvar=clinvar)
    parsed = dbr_genotype.parse_genotype_file(input_path, keep=keep)

    panel = dbr_ancestry.bundled_panel()
    anc = dbr_ancestry.call_ancestry(dbr_genotype.resolve_panel(parsed, panel), self_reported_ancestry, panel)

    pgs, pgs_vc = _pgs(oram_verified, anc, parsed)
    t1d, t1d_ctx = _t1d(verified, ensembl, gnomad, parsed, anc)
    mono_full = dbr_monogenic.screen(parsed, verified, ensembl, clinvar)
    part, part_vc = _partition(verified, ensembl, parsed, anc)
    mono = {k: v for k, v in mono_full.items() if k not in ("build", "flipped_strand_sites", "notes")}
    mono["findings"] = [{k: v for k, v in f.items() if k != "strand_flipped"} for f in mono_full["findings"]]
    mono["notes"] = [n for n in mono_full.get("notes", []) if "build" not in n.lower()] if mono_full["status"] == "SCREENED" else mono_full.get("notes", [])
    rec = dbr_clinical.recommend(clinical, mono, {"verdict": t1d["gate"]["verdict"], "lo": (t1d["score"] or {}).get("lo") if t1d["centile"] else None}, verified)

    data = {
        "run_label": label, "synthetic_label": dbr_synthetic.SYNTHETIC_LABEL if label else None,
        "assay": dbr_gate.assay_verdict(parsed.kind),
        "ancestry": {"method": anc.method, "superpop": anc.superpop, "posterior": anc.posterior, "confidence": anc.confidence,
                     "aim_coverage": anc.aim_coverage, "notes": list(anc.notes)},
        "t1d": t1d, "t1d_pgs": pgs, "monogenic": mono, "partition": part, "recommendation": rec,
        "withheld": verified["withheld"], "unconfirmed": UNCONFIRMED,
        "fixtures": dbr_fixtures.fixture_dates(),
    }
    summary = {"t1d_verdict": t1d["gate"]["verdict"], "pgs_score": pgs["score"]["status"], "monogenic_status": mono["status"], "partition_verdict": part["gate"]["verdict"],
               "recommendation": rec["recommendation"]["id"], "ancestry": anc.superpop, "synthetic": bool(label)}
    envelope = {"skill": SKILL, "version": skill_version(__file__), "summary": summary, "data": data, "disclaimer": DISCLAIMER}
    write_text_lf_atomic(out / "result.json", json.dumps(envelope, indent=2, sort_keys=True, default=str) + "\n")
    blocks = dbr_report.build_blocks(data)
    write_text_lf_atomic(out / "report.md", dbr_report.render_markdown(blocks))
    write_text_lf_atomic(out / "report.html", dbr_report.render_html(blocks))
    vc_t = t1d_ctx["calls"]
    qc = {"input_file": input_path.name, "input_sha256": _sha256(input_path), "format": parsed.fmt, "kind": parsed.kind, "declared_build": parsed.declared_build,
          "build_used_by_t1d_panel": vc_t.build, "positions_verified": vc_t.positions_verified, "build_conflict": vc_t.build_conflict, "notes": vc_t.notes,
          "monogenic_build": mono_full.get("build"), "monogenic_notes": mono_full.get("notes", []), "flipped_strand_sites": mono_full.get("flipped_strand_sites", 0),
          "n_calls_read": len(parsed.calls), "n_vcf_records_kept": len(parsed.records), "n_no_call": parsed.n_no_call,
          "t1d_call_status": {s: sum(1 for c in vc_t.calls.values() if c.status == s) for s in sorted({c.status for c in vc_t.calls.values()})},
          "pgs_call_status": {st: sum(1 for c in pgs_vc.calls.values() if c.status == st) for st in sorted({c.status for c in pgs_vc.calls.values()})} if pgs_vc else {},
          "partition_call_status": {s: sum(1 for c in part_vc.calls.values() if c.status == s) for s in sorted({c.status for c in part_vc.calls.values()})},
          "strand_flipped_t1d": sorted(r for r, c in vc_t.calls.items() if c.strand == "flipped")}
    write_text_lf_atomic(out / "input_qc.json", json.dumps(qc, indent=2, sort_keys=True) + "\n")
    tables = _write_tables(out, data)
    if write_repro:
        _write_repro(out, [out / "report.md", out / "report.html", out / "result.json", out / "input_qc.json", *tables],
                     repro_args if repro_args is not None else _args_for(input_path, out, clinical, self_reported_ancestry))
    return data


def _write_tables(out: Path, data: dict) -> list[Path]:
    (out / "tables").mkdir(exist_ok=True)
    files = []
    p = out / "tables" / "monogenic_findings.tsv"
    lines = ["gene\tvcv\tclassification\treview_status\tlast_evaluated\tzygosity"] + [
        f"{f['gene']}\t{f['vcv']}\t{f['classification']}\t{f['review_status']}\t{f['last_evaluated']}\t{f['zygosity']}" for f in data["monogenic"]["findings"]]
    write_text_lf_atomic(p, "\n".join(lines) + "\n")
    files.append(p)
    p = out / "tables" / "pgs_candidates.tsv"
    lines = ["pgs_id\tname\tvariants\thla_rows\tscoreable_rows\tmhc_snps\tdev_ancestry\tdev_cohorts\teval_ancestry\teval_cohorts\tpublication\tpasses_rules\tfailed_rules"]
    for c in data["t1d_pgs"]["candidates"]:
        j = lambda v: "not inspected" if v is None else str(v)
        lines.append("\t".join([c["pgs_id"], c["name"], str(c["variants"]), j(c["hla_rows"]), j(c["scoreable_rows"]), j(c["mhc_snps"]), json.dumps(c["dev_ancestry"]),
                                ",".join(c["dev_cohorts"]) or "not reported", json.dumps(c["eval_ancestry"]), ",".join(c["eval_cohorts"]) or "not reported", c["publication"],
                                str(c["passes"]), ",".join(c["failed"])]))
    write_text_lf_atomic(p, "\n".join(lines) + "\n")
    files.append(p)
    if data["partition"]["clusters"]:
        p = out / "tables" / "partitioned_scores.tsv"
        lines = ["process\tknown\tlo\thi\tshare_lo\tshare_hi\tn_variants"] + [
            f"{c['label']}\t{c['known']}\t{c['lo']}\t{c['hi']}\t{c['share_lo']}\t{c['share_hi']}\t{c['n_variants']}" for c in data["partition"]["clusters"]]
        write_text_lf_atomic(p, "\n".join(lines) + "\n")
        files.append(p)
    return files


def _args_for(input_path: Path, out: Path, c: dbr_clinical.Clinical, anc: str | None) -> list:
    a: list = ["--input", ReproPath(input_path, "auto"), "--output", ReproPath(out, "output_dir")]
    for flag, val in (("--age-at-diagnosis", c.age_at_diagnosis), ("--bmi", c.bmi), ("--diabetes-duration-years", c.diabetes_duration_years),
                      ("--self-reported-ancestry", anc)):
        if val is not None:
            a += [flag, str(val)]
    for flag, val in (("--autoantibodies", c.autoantibodies), ("--c-peptide", c.c_peptide), ("--family-history", c.family_history)):
        if val != "unknown":
            a += [flag, val]
    return a


def _write_repro(out: Path, files: list[Path], args: list) -> None:
    cmd = ReproCommand(
        script_path=Path("skills/diabetes-reclassifier/diabetes_reclassifier.py"), args=args,
        comment="Regenerates every output of this run, then verifies the SHA-256 of each against the recorded checksums.",
        preflight=['ORIG_SUMS="$(mktemp)"', 'cp "$OUTPUT_DIR/reproducibility/checksums.sha256" "$ORIG_SUMS"'])
    script = write_portable_commands_sh(out, cmd, repo_root=REPO_ROOT)
    verify = ['', 'echo "Verifying SHA-256 checksums of the regenerated outputs ..."',
              '( cd "$OUTPUT_DIR" && if command -v sha256sum >/dev/null 2>&1; then sha256sum -c "$ORIG_SUMS"; else shasum -a 256 -c "$ORIG_SUMS"; fi )',
              'echo "OK: every output reproduced byte for byte"']
    write_text_lf_atomic(script, script.read_text() + "\n".join(verify) + "\n")
    write_environment_yml(out, "clawbio-diabetes-reclassifier", pip_deps=[])
    write_checksums(files, out, anchor=out)


def demo_scenarios() -> list[dict]:
    """Name, example file, clinical inputs and ancestry for each demo genome (all synthetic)."""
    return [
        dict(name="t1d_high_vcf", file="synthetic_t1d_high.vcf", ancestry="EUR", clinical=dict(age_at_diagnosis=9.0, autoantibodies="negative")),
        dict(name="t1d_low_vcf", file="synthetic_t1d_low.vcf", ancestry="EUR", clinical=dict(age_at_diagnosis=24.0, bmi=31.0, autoantibodies="negative", c_peptide="detectable", diabetes_duration_years=7)),
        dict(name="gck_expert_panel_vcf", file="synthetic_gck_variant.vcf", ancestry="EUR", clinical=dict(age_at_diagnosis=14.0, autoantibodies="negative", family_history="parent_and_relatives")),
        dict(name="dtc_array", file="synthetic_dtc_array.txt", ancestry="EUR", clinical=dict(age_at_diagnosis=30.0, autoantibodies="unknown")),
        dict(name="non_european_abstains", file="synthetic_t1d_high.vcf", ancestry="AFR", clinical=dict(age_at_diagnosis=9.0, autoantibodies="positive")),
    ]


def run_demo(out: Path) -> dict:
    out = Path(out)
    _prepare_output(out)
    results = {}
    for s in demo_scenarios():
        sub = out / s["name"]
        results[s["name"]] = run(EXAMPLES / s["file"], sub, clinical=dbr_clinical.Clinical(**s["clinical"]), self_reported_ancestry=s["ancestry"], label=s["name"],
                                 repro_args=["--input", ReproPath(EXAMPLES / s["file"], "auto"), "--output", ReproPath(sub, "output_dir"), "--self-reported-ancestry", s["ancestry"]])
    rows = [[n, r["t1d"]["gate"]["verdict"], r["monogenic"]["status"], r["partition"]["gate"]["verdict"], r["recommendation"]["recommendation"]["id"]] for n, r in results.items()]
    blocks = [("h", 1, "Diabetes reclassifier: demo"), ("banner", dbr_synthetic.SYNTHETIC_LABEL),
              ("p", "Five synthetic genomes, each run end to end. Open each folder for its own report.md and report.html."),
              ("table", ["Scenario", "Type 1 score", "Monogenic screen", "Partitioned", "Confirm next"], rows),
              ("h", 2, "Disclaimer"), ("p", DISCLAIMER)]
    write_text_lf_atomic(out / "report.md", dbr_report.render_markdown(blocks))
    write_text_lf_atomic(out / "report.html", dbr_report.render_html(blocks))
    envelope = {"skill": SKILL, "version": skill_version(__file__), "summary": {"scenarios": sorted(results)}, "data": {"runs": sorted(results)}, "disclaimer": DISCLAIMER}
    write_text_lf_atomic(out / "result.json", json.dumps(envelope, indent=2, sort_keys=True) + "\n")
    files = [out / "report.md", out / "report.html", out / "result.json"]
    for n in results:
        files += [out / n / f for f in ("report.md", "report.html", "result.json", "input_qc.json")]
    _write_repro(out, files, ["--demo", "--output", ReproPath(out, "output_dir")])
    return results


def _build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", type=Path, help="a VCF (.vcf or .vcf.gz) or 23andMe / AncestryDNA raw data (.txt or .gz; reduced function: no monogenic screen)")
    ap.add_argument("--output", type=Path, required=True, help="output directory (must be empty, or a previous diabetes-reclassifier run)")
    ap.add_argument("--demo", action="store_true", help="run the bundled synthetic genomes")
    ap.add_argument("--age-at-diagnosis", type=float, help="years (use a fraction for infants: 0.4 = about 5 months)")
    ap.add_argument("--bmi", type=float)
    ap.add_argument("--autoantibodies", choices=list(dbr_clinical.AB), default="unknown", help="islet autoantibody status")
    ap.add_argument("--c-peptide", choices=list(dbr_clinical.CP), default="unknown")
    ap.add_argument("--family-history", choices=list(dbr_clinical.FH), default="unknown",
                    help="parent_and_relatives: diabetes in a parent and that parent's first-degree relatives")
    ap.add_argument("--diabetes-duration-years", type=float)
    ap.add_argument("--self-reported-ancestry", choices=list(dbr_ancestry.VALID_SELF_REPORT), help="used when ancestry cannot be inferred (always for a VCF)")
    return ap


def main(argv: list[str] | None = None) -> int:
    ap = _build_parser()
    args = ap.parse_args(argv)
    if args.demo:
        run_demo(args.output)
        print(f"Demo written to {args.output}")
        return 0
    if not args.input:
        ap.error("--input is required unless --demo is given")
    try:
        clinical = dbr_clinical.Clinical(age_at_diagnosis=args.age_at_diagnosis, bmi=args.bmi, autoantibodies=args.autoantibodies, c_peptide=args.c_peptide,
                                         family_history=args.family_history, diabetes_duration_years=args.diabetes_duration_years)
        run(args.input, args.output, clinical=clinical, self_reported_ancestry=args.self_reported_ancestry)
    except (dbr_genotype.GenotypeFileError, ValueError, FileNotFoundError, FileExistsError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"Wrote {args.output / 'report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

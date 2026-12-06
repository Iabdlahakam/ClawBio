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
import dbr_clinical_synthesis  # noqa: E402
import dbr_reference  # noqa: E402
import dbr_workup  # noqa: E402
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
    "Oram 2016 / Patel 2016 are not open access: only their PubMed abstracts were quoted, so the Oram weights are not curated. The type 1 score is GRS2 (Sharp 2019, PGS000024), chosen by the rules in the report; whether its papers validated it in every ancestry the catalogue lists was not checked beyond the catalogue's own records.",
    "The selection rules, the ranking by evaluation sample size, the MHC rule and the 0.005 weight tolerance of the catalogue cross-check are design choices of this skill, not published rules. The rules were revised after the first run: see the selection history in the report.",
    "The type 1 score is not reported from an array (ARRAY_DRDQ_TAGS_NOT_STRAND_RESOLVABLE): four DR-DQ tag SNPs can read two ways on opposite strands without a REF base. Whether a given consumer array carries all 14 tag probes was not checked.",
    "Whether an exome VCF contains the 14 DR-DQ tag SNPs and the other score variants was not measured (no exome target file was available). A missing DR-DQ tag withholds the score.",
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
    amb = model.strand_ambiguous_tags()
    inp = dbr_gate.t1d_input_verdict(parsed.kind, amb)
    out: dict = {"gate": gate, "input": {**inp, "strand_ambiguous_tags": amb}, "score": None, "centile": None, "evidence_grade": None}
    observed = sum(1 for c in vc.calls.values() if c.status == "ok")
    if inp["verdict"] == "UNSUPPORTED":
        out["input"]["tag_status"] = {h.marker: vc.calls[h.marker].status for h in model.haps if h.marker in vc.calls}
        out["withheld_reason"] = f"UNSUPPORTED_INPUT {inp['reason_code']}: {dbr_gate.REASONS[inp['reason_code']]}"
    elif gate["verdict"] == "ABSTAIN":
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


def _selection(oram_verified, verified, t1d_model) -> dict:
    """Provenance for the choice of the type 1 score: the catalogue comparison, the rules and their history, the gate by ancestry, the catalogue's own
    evaluations of the chosen score and a cross-check of the curated weights against the catalogue file. Nothing here is scored."""
    cands = dbr_pgs.load_candidates()
    sel = dbr_pgs.select_candidate(cands["candidates"])
    chosen = sel["chosen"]
    compact = [{"pgs_id": c["id"], "name": c["name"], "variants": c["variants_number"], "hla_rows": c["hla_rows"], "scoreable_rows": c["scoreable_rows"],
                "mhc_snps": c["mhc_snps"], "dev_n": c["dev_n"], "dev_ancestry": c["dev_ancestry"], "dev_cohorts": c["dev_cohorts"], "eval_ancestry": c["eval_ancestry"],
                "eval_cohorts": c["eval_cohorts"], "evidence_n": t["evidence_n"], "best_auroc": t["best_auroc"],
                "publication": f"{c['publication']['firstauthor']} {(c['publication']['date_publication'] or '')[:4]} doi:{c['publication']['doi']}",
                "inspected": c["inspected"], "passes": t["passes"], "failed": t["failed"]}
               for c, t in zip(sorted(cands["candidates"], key=lambda x: x["id"]), sel["table"])]
    oram_model = dbr_oram.build_model(oram_verified, {})
    out: dict = {"selection": {"chosen": chosen, "reason": sel["reason"], "rules": sel["rules"], "ranking": sel["ranking"], "history": sel["history"], "table": sel["table"],
                               "retrieved": cands["retrieved"], "source": cands["source"], "trait": cands["trait"], "n_scores": len(cands["candidates"])},
                 "candidates": compact, "license": cands["candidates"][0]["license"], "implemented_by": dbr_pgs.IMPLEMENTED.get(chosen),
                 "gate_table": dbr_gate.gate_table(verified),
                 "evaluations_by_ancestry": dbr_pgs.evaluations_by_ancestry(cands, chosen) if chosen else {},
                 "crosscheck": dbr_pgs.crosscheck_grs2(t1d_model, dbr_pgs.read_fixture_scoring(chosen, "GRCh37")) if chosen == "PGS000024" else None,
                 "percentile_note": ("The PGS Catalog provides no reference distribution for the chosen score or for any of the " f"{len(cands['candidates'])} type 1 diabetes scores "
                                     f"({cands['performance_scan']['n_records']} performance records, retrieved {cands['retrieved']}); the centile bracket reported with the score comes from "
                                     "Table 1 of Sharp 2019 (UK Biobank European population), not from the catalogue."),
                 "oram_context": {"published": dbr_oram.published(oram_verified), "weights_status": oram_model.withheld_reason,
                                  "explanation": dbr_oram.withheld_explanation(oram_verified, oram_model),
                                  "sources": {k: {f: m[f] for f in ("citation", "pmid", "url", "licence", "retrieved")} for k, m in oram_verified["sources"].items()},
                                  "note": "Published context from the PubMed abstracts, not applied: the Oram 2016 weights are not curated and the cut-offs belong to that score on its own scale."}}
    return out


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
        label: str | None = None, repro_args: list | None = None, write_repro: bool = True,
        override_monogenic_triage: bool = False) -> dict:
    input_path, out = Path(input_path), Path(output_dir)
    clinical = clinical or dbr_clinical.Clinical()
    _prepare_output(out)
    verified = dbr_sources.load_verified()
    oram_verified = dbr_oram.load_verified_oram()
    ensembl, gnomad, clinvar = dbr_fixtures.load_ensembl(), dbr_fixtures.load_gnomad_hla(), dbr_fixtures.load_clinvar()

    t1d_model = dbr_t1d.build_model(verified, ensembl, gnomad)
    part_model = dbr_partition.build_model(verified, ensembl)
    panel_pos = {(v["chrom"], v[b]) for pnl in (t1d_model.panel(), part_model.panel()) for v in pnl.values() for b in ("GRCh37", "GRCh38") if v.get(b)}
    keep = dbr_monogenic.keep_predicate(ensembl, ("GCK", "HNF1A", "HNF4A", "BLK", "KLF11", "PAX4", "APPL1"), extra=lambda c, p: (c, p) in panel_pos, clinvar=clinvar)
    parsed = dbr_genotype.parse_genotype_file(input_path, keep=keep)

    panel = dbr_ancestry.bundled_panel()
    anc = dbr_ancestry.call_ancestry(dbr_genotype.resolve_panel(parsed, panel), self_reported_ancestry, panel)

    selection = _selection(oram_verified, verified, t1d_model)
    t1d, t1d_ctx = _t1d(verified, ensembl, gnomad, parsed, anc)
    triage = dbr_clinical_synthesis.triage(clinical, t1d, verified, override=override_monogenic_triage)
    if parsed.kind != "vcf" or triage["screen"]:
        mono_full = dbr_monogenic.screen(parsed, verified, ensembl, clinvar)
    else:
        mono_full = {
            "status": "NOT_INDICATED", "reason_code": "CLINICAL_TRIAGE", "build": None,
            "findings": [], "genes": [], "unclassified_sites": 0,
            "notes": ["Monogenic testing is not indicated on these inputs: " + "; ".join(triage["reasons"]) + "."],
        }
    part, part_vc = _partition(verified, ensembl, parsed, anc)
    mono = {k: v for k, v in mono_full.items() if k not in ("build", "flipped_strand_sites", "notes")}
    mono["findings"] = [{k: v for k, v in f.items() if k != "strand_flipped"} for f in mono_full["findings"]]
    mono["notes"] = [n for n in mono_full.get("notes", []) if "build" not in n.lower()] if mono_full["status"] == "SCREENED" else mono_full.get("notes", [])
    rec = dbr_clinical.recommend(clinical, mono, {"verdict": t1d["gate"]["verdict"], "lo": (t1d["score"] or {}).get("lo") if t1d["centile"] else None}, verified)

    synthesis = dbr_clinical_synthesis.synthesise(
        dbr_clinical_synthesis.pattern_for(clinical, triage, mono), dbr_clinical_synthesis.load_evidence(),
    )
    synthesis["abstention"] = dbr_clinical_synthesis.next_on_abstention(
        mono, rec["recommendation"], anc.superpop, t1d, part,
    ) if synthesis["consistent_with"] is None else None

    data = {
        "run_label": label, "synthetic_label": dbr_synthetic.SYNTHETIC_LABEL if label else None,
        "assay": dbr_gate.assay_verdict(parsed.kind),
        "ancestry": {"method": anc.method, "superpop": anc.superpop, "posterior": anc.posterior, "confidence": anc.confidence,
                     "aim_coverage": anc.aim_coverage, "notes": list(anc.notes)},
        "t1d": t1d, "t1d_selection": selection, "monogenic": mono, "partition": part, "recommendation": rec,
        "monogenic_triage": triage, "clinical_synthesis": synthesis,
        "withheld": verified["withheld"], "unconfirmed": UNCONFIRMED,
        "fixtures": dbr_fixtures.fixture_dates(),
    }
    summary = {"t1d_verdict": t1d["gate"]["verdict"], "monogenic_status": mono["status"], "partition_verdict": part["gate"]["verdict"],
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
          "partition_call_status": {s: sum(1 for c in part_vc.calls.values() if c.status == s) for s in sorted({c.status for c in part_vc.calls.values()})},
          "strand_flipped_t1d": sorted(r for r, c in vc_t.calls.items() if c.strand == "flipped")}
    write_text_lf_atomic(out / "input_qc.json", json.dumps(qc, indent=2, sort_keys=True) + "\n")
    tables = _write_tables(out, data)
    if write_repro:
        _write_repro(out, [out / "report.md", out / "report.html", out / "result.json", out / "input_qc.json", *tables],
                     repro_args if repro_args is not None else _args_for(input_path, out, clinical, self_reported_ancestry,
                                                   override_monogenic_triage))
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
    lines = ["pgs_id\tname\tvariants\thla_rows\tscoreable_rows\tmhc_snps\tdev_ancestry\tdev_cohorts\teval_ancestry\teval_cohorts\tlargest_auroc_sample\tbest_auroc_in_it\tpublication\tpasses_rules\tfailed_rules"]
    for c in data["t1d_selection"]["candidates"]:
        j = lambda v: "not inspected" if v is None else str(v)
        lines.append("\t".join([c["pgs_id"], c["name"], str(c["variants"]), j(c["hla_rows"]), j(c["scoreable_rows"]), j(c["mhc_snps"]), json.dumps(c["dev_ancestry"]),
                                ",".join(c["dev_cohorts"]) or "not reported", json.dumps(c["eval_ancestry"]), ",".join(c["eval_cohorts"]) or "not reported", j(c["evidence_n"]), j(c["best_auroc"]), c["publication"],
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


def _args_for(input_path: Path, out: Path, c: dbr_clinical.Clinical, anc: str | None,
              override_monogenic_triage: bool = False) -> list:
    a: list = ["--input", ReproPath(input_path, "auto"), "--output", ReproPath(out, "output_dir")]
    for flag, val in (("--age-at-diagnosis", c.age_at_diagnosis), ("--bmi", c.bmi), ("--diabetes-duration-years", c.diabetes_duration_years),
                      ("--self-reported-ancestry", anc)):
        if val is not None:
            a += [flag, str(val)]
    for flag, val in (("--autoantibodies", c.autoantibodies), ("--c-peptide", c.c_peptide), ("--family-history", c.family_history)):
        if val != "unknown":
            a += [flag, val]
    if c.insulin_resistance_pattern:
        a.append("--insulin-resistance-pattern")
    if override_monogenic_triage:
        a.append("--override-monogenic-triage")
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


CLINICAL_CASES = SKILL_DIR / "clinical_cases"


def run_clinical_demo(out: Path) -> dict:
    """The five synthetic clinical cases, each written as a clinical workup (report.md) beside the technical report."""
    out = Path(out)
    _prepare_output(out)
    cases = json.loads((CLINICAL_CASES / "cases.json").read_text(encoding="utf-8"))["cases"]
    reference = dbr_reference.load_reference()
    results = {}
    for case in cases:
        sub, vcf = out / case["name"], CLINICAL_CASES / case["file"]
        data = run(vcf, sub, clinical=dbr_clinical.Clinical(**case["clinical"]), self_reported_ancestry=case["ancestry"], label=f"SYNTHETIC clinical case {case['name']}", write_repro=False)
        for ext in ("md", "html"):
            (sub / f"report.{ext}").replace(sub / f"technical_report.{ext}")
        blocks = dbr_workup.build_workup_blocks(data, case, reference)
        write_text_lf_atomic(sub / "report.md", dbr_report.render_markdown(blocks))
        write_text_lf_atomic(sub / "report.html", dbr_report.render_html(blocks))
        results[case["name"]] = data
    index = [[c["entered"]["title"], f"[report]({c['name']}/report.md)"] for c in cases]
    blocks = [("h", 1, "Diabetes clinical workup: demo"), ("banner", dbr_synthetic.SYNTHETIC_LABEL),
              ("p", "Five synthetic clinical cases, each written as a workup: data entered, clinical assessment, gate decision, genetics, interpretation. technical_report.md in each folder holds the module-by-module output."),
              ("table", ["Case", "Workup"], index)] + dbr_workup.evidence_blocks() + [("h", 2, "Disclaimer"), ("p", DISCLAIMER)]
    write_text_lf_atomic(out / "report.md", dbr_report.render_markdown(blocks))
    write_text_lf_atomic(out / "report.html", dbr_report.render_html(blocks))
    envelope = {"skill": SKILL, "version": skill_version(__file__), "summary": {"scenarios": sorted(results)}, "data": {"runs": sorted(results)}, "disclaimer": DISCLAIMER}
    write_text_lf_atomic(out / "result.json", json.dumps(envelope, indent=2, sort_keys=True) + "\n")
    files = [out / "report.md", out / "report.html", out / "result.json"]
    for n in results:
        files += [out / n / f for f in ("report.md", "report.html", "technical_report.md", "technical_report.html", "result.json", "input_qc.json")]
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
    ap.add_argument("--insulin-resistance-pattern", action="store_true",
                    help="clinician-supplied insulin-resistance phenotype")
    ap.add_argument("--override-monogenic-triage", action="store_true",
                    help="run the VCF monogenic screen despite clinical triage and report the override")
    return ap


def main(argv: list[str] | None = None) -> int:
    ap = _build_parser()
    args = ap.parse_args(argv)
    if args.demo:
        run_clinical_demo(args.output)
        print(f"Demo written to {args.output}")
        return 0
    if not args.input:
        ap.error("--input is required unless --demo is given")
    try:
        clinical = dbr_clinical.Clinical(age_at_diagnosis=args.age_at_diagnosis, bmi=args.bmi, autoantibodies=args.autoantibodies, c_peptide=args.c_peptide,
                                         family_history=args.family_history, diabetes_duration_years=args.diabetes_duration_years,
                                         insulin_resistance_pattern=args.insulin_resistance_pattern)
        run(args.input, args.output, clinical=clinical, self_reported_ancestry=args.self_reported_ancestry,
            override_monogenic_triage=args.override_monogenic_triage)
    except (dbr_genotype.GenotypeFileError, ValueError, FileNotFoundError, FileExistsError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"Wrote {args.output / 'report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""glp1_response.py: genotype-based estimate of GLP-1 medicine response (weight loss, HbA1c, GI side effects) with intervals,
evidence grades, inferred ancestry and an explicit transferability verdict. Research use only; not a treatment recommendation.

  uv run python clawbio.py run glp1-response --demo --output <dir>
  uv run python clawbio.py run glp1-response --input genome.txt --output <dir> --age 52 --sex F --drug tirzepatide

Every effect size, CI and sample size is found verbatim in a saved excerpt of its source paper or it is withheld. See SKILL.md.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
REPO_ROOT = SKILL_DIR.parent.parent
for _p in (str(REPO_ROOT), str(SKILL_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import glp1_ancestry  # noqa: E402
import glp1_fixtures  # noqa: E402
import glp1_gapmap  # noqa: E402
import glp1_genotype  # noqa: E402
import glp1_ld  # noqa: E402
import glp1_popgen  # noqa: E402
import glp1_report  # noqa: E402
import glp1_sources  # noqa: E402
from clawbio.common.report import DISCLAIMER, skill_version  # noqa: E402
from clawbio.common.reproducibility import (  # noqa: E402
    ReproCommand, ReproPath, write_checksums, write_environment_yml, write_portable_commands_sh)
from clawbio.common.textio import write_text_lf_atomic  # noqa: E402
from glp1_estimate import OUTCOMES, Person, estimate_all  # noqa: E402

SKILL = "glp1-response"
EXAMPLES = SKILL_DIR / "examples"
CHURCH = REPO_ROOT / "skills" / "genome-compare" / "data" / "george_church_23andme.txt.gz"
SYNTHETIC_LABEL = ("SYNTHETIC DEMONSTRATION. The genotype in this run was written by hand for the demo; it is not a real person. "
                   "It shows the pipeline working, nothing more.")
DEMO_PERSON = dict(age=52, sex="F", bmi=35.1, diabetes=True, drug="tirzepatide")
SOURCE_LABELS = {"nature2026": "Nature 2026 (PMC13190316)", "dawed2023": "Dawed 2023 abstract (PubMed 36528349)"}


def _is_own_output(d: Path) -> bool:
    """A folder this skill wrote: its replay script names this script, or (a --demo sub-run) its result.json is ours."""
    cmd = d / "reproducibility" / "commands.sh"
    if cmd.is_file() and "glp1_response.py" in cmd.read_text(errors="replace"):
        return True
    res = d / "result.json"
    try:
        return res.is_file() and json.loads(res.read_text()).get("skill") == SKILL
    except (ValueError, OSError):
        return False


def _prepare_output(out: Path) -> None:
    if out.exists() and any(out.iterdir()) and not _is_own_output(out):
        raise FileExistsError(f"{out} already holds files that are not a previous glp1-response run; choose an empty directory")
    out.mkdir(parents=True, exist_ok=True)


def _claim(c):
    return glp1_sources.claim_value(c)


def _evidence(verified: dict) -> dict:
    ev = {}
    for v in verified["variants"]:
        e = v["effect"]
        quotes = []

        def add(entry, about):
            if entry and entry.get("verified"):
                quotes.append({"quote": entry["quote"], "source": entry["source"], "about": about})
        add(e["value"], "effect size" + (" and 95% CI" if e.get("ci_low") else ""))
        add(v.get("n"), "sample size")
        add(v.get("p_value"), "P value")
        add(v.get("discovery_quote"), "discovery population")
        add(v.get("drug_note"), "drug")
        add(v.get("conflict"), "conflicting prior evidence")
        for sp, t in v.get("transfer", {}).items():
            add(t["quote"], f"{sp} retest ({t['level']})")
        seen, uniq = set(), []
        for q in quotes:                                   # one quote can back several fields; print it once
            if (q["quote"], q["source"]) not in seen:
                seen.add((q["quote"], q["source"]))
                uniq.append(q)
        ev[v["rsid"]] = {
            "gene": v["gene"], "consequence": v["consequence"], "outcome": v["outcome_label"], "outcome_kind": v["outcome_kind"],
            "effect_allele": v["effect_allele"], "ref": v["ref"], "alt": v["alt"],
            "effect": {"type": e["type"], "unit": e["unit"], "value": _claim(e["value"]), "ci_low": _claim(e.get("ci_low")),
                       "ci_high": _claim(e.get("ci_high")), "se": _claim(e.get("se")),
                       "pct_bmi": _claim(e.get("also_pct_bmi"))},
            "n": _claim(v.get("n")), "p_value": _claim(v.get("p_value")), "grade": v["grade"], "conflicting": v["conflicting"],
            "drug_scope": v["drug_scope"], "drug_class_only": v["drug_class_only"], "requires_t2d": v["requires_t2d"],
            "discovery_label": v["discovery_label"], "discovery_super_pops": v["discovery_super_pops"],
            "transfer": {sp: t["level"] for sp, t in v.get("transfer", {}).items()}, "quotes": quotes,
        }
    return ev


def _population_context(verified: dict) -> dict:
    fx = glp1_fixtures.load_gnomad()
    groups = ["nfe", "mid", "sas", "eas", "afr", "amr", "asj", "fin", "ami", "remaining"]
    rows = {}
    for v in verified["variants"]:
        rows[v["rsid"]] = {"allele": v["effect_allele"],
                           "af": {g: glp1_fixtures.allele_freq(fx, v["rsid"], g, "genome" if fx["variants"][v["rsid"]]["genome"] else "exome")
                                  for g in groups}}
        # gnomAD alleles are on the forward strand relative to the site's ref/alt: report the EFFECT allele's frequency
        if v["effect_allele"] == v["ref"]:
            rows[v["rsid"]]["af"] = {g: (None if f is None else 1 - f) for g, f in rows[v["rsid"]]["af"].items()}
    return {"dataset": fx["dataset"], "reference_genome": fx["reference_genome"], "fetched": fx["fetched"], "groups": groups,
            "labels": glp1_fixtures.POP_LABELS, "variants": rows}


def _sources_view(cur: dict) -> dict:
    return {k: {"label": SOURCE_LABELS.get(k, k), "citation": m["citation"], "url": m["url"], "licence": m["licence"],
                "text_read": m["text_read"]} for k, m in cur["sources"].items()}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_tables(out: Path, data: dict) -> list[Path]:
    t = out / "tables"
    t.mkdir(exist_ok=True)
    p1 = t / "variant_calls.tsv"
    lines = ["rsid\tgene\teffect_allele\tcall_status\tdosage\tgrade"]
    for rsid, v in data["variants"].items():
        lines.append(f"{rsid}\t{v['gene']}\t{v['effect_allele']}\t{v['call_status']}\t{'' if v['dosage'] is None else v['dosage']}\t{v['grade']}")
    write_text_lf_atomic(p1, "\n".join(lines) + "\n")
    p2 = t / "outcomes.tsv"
    lines = ["outcome\tverdict\tpoint\tlo\thi\tunit\tgrade\treason_codes"]
    for k in OUTCOMES:
        o = data["outcomes"][k]
        e = o["estimate"]
        lines.append(f"{k}\t{o['verdict']}\t{'' if not e else e['point']}\t{'' if not e else e['lo']}\t{'' if not e else e['hi']}\t"
                     f"{o['unit']}\t{o['grade'] or ''}\t{','.join(o['reason_codes'])}")
    write_text_lf_atomic(p2, "\n".join(lines) + "\n")
    p3 = t / "population_frequencies.tsv"
    pc = data["population_context"]
    lines = ["rsid\teffect_allele\t" + "\t".join(pc["groups"])]
    for rsid, r in pc["variants"].items():
        lines.append(f"{rsid}\t{r['allele']}\t" + "\t".join("" if r["af"][g] is None else f"{r['af'][g]:.6f}" for g in pc["groups"]))
    write_text_lf_atomic(p3, "\n".join(lines) + "\n")
    return [p1, p2, p3]


def run(input_path: Path, output_dir: Path, *, person: Person | None = None, self_reported_ancestry: str | None = None,
        ld_provider="published", min_proxy_r2: float = 0.8, label: str | None = None, repro_args: list | None = None,
        write_repro: bool = True, live_fetcher=None, verify_live: bool = False, gap_map: bool = False,
        population_analysis: bool = False, gap_fixture: Path | None = None, gap_fetcher=None) -> dict:
    """Run one genome. Returns the `data` dict that was written to result.json.

    gap_map / population_analysis add the evidence-gap table and the gnomAD population analysis as sections and files. They do
    not depend on the genome, so the byte-identity properties below are unaffected.
    """
    input_path, out = Path(input_path), Path(output_dir)
    person = person or Person()
    _prepare_output(out)
    cur = glp1_sources.load_curation()
    live = None
    if verify_live:
        texts = glp1_sources.fetch_source_texts(cur, live_fetcher)
        verified = glp1_sources.finalise(glp1_sources.verify_curation(cur, texts))
        diffs = glp1_fixtures.refetch_and_compare(glp1_fixtures.load_gnomad(), glp1_fixtures.gnomad_http_fetcher)
        live = {"sources": "re-fetched and re-verified", "drift": glp1_sources.drift_report(cur, live_fetcher), "gnomad_differences": diffs}
    else:
        verified = glp1_sources.finalise(glp1_sources.verify_curation(cur, glp1_sources.load_source_texts(cur)))
    coords = glp1_sources.load_coordinates(cur)

    parsed = glp1_genotype.parse_genotype_file(input_path)
    vcalls = glp1_genotype.call_variants(parsed, coords)
    panel = glp1_ancestry.bundled_panel()
    anc = glp1_ancestry.call_ancestry(glp1_genotype.resolve_panel(parsed, panel), self_reported_ancestry, panel)

    if ld_provider == "published":
        provider = glp1_ld.ProviderChain([glp1_ld.PublishedLDProvider(verified)])
    elif ld_provider == "1000g":
        provider = glp1_ld.ProviderChain([glp1_ld.OneKGLDProvider(), glp1_ld.PublishedLDProvider(verified)])
    else:
        provider = ld_provider
    by_rsid = parsed.alleles_by_rsid()
    est = estimate_all(verified, vcalls.calls, person, anc, ld_provider=provider, min_proxy_r2=min_proxy_r2, typed_alleles=by_rsid.get)

    evidence = _evidence(verified)
    variants = {rsid: {"gene": evidence[rsid]["gene"], "effect_allele": evidence[rsid]["effect_allele"], "ref": evidence[rsid]["ref"],
                       "alt": evidence[rsid]["alt"], "call_status": c.status, "dosage": c.dosage, "grade": evidence[rsid]["grade"]}
                for rsid, c in vcalls.calls.items()}
    data = {
        "run_label": label,
        "outcomes": est["outcomes"], "clinical_context": est["clinical_context"],
        "ancestry": {"method": anc.method, "superpop": anc.superpop, "posterior": anc.posterior, "confidence": anc.confidence,
                     "aim_coverage": anc.aim_coverage, "notes": list(anc.notes)},
        "variants": variants, "evidence": evidence, "sources": _sources_view(cur), "withheld": verified["withheld"],
        "population_context": _population_context(verified),
        "ld": {"min_r2": min_proxy_r2, "providers": [list(x) for x in getattr(provider, "log", [])]},
        "study_caveats": [c["quote"]["quote"] for c in verified.get("study_caveats", []) if c["quote"].get("verified")],
    }
    if live:
        data["live_verification"] = live
    data.update(_extras(verified, gap_map, population_analysis, gap_fixture, verify_live, gap_fetcher))
    summary = {"verdicts": {k: data["outcomes"][k]["verdict"] for k in OUTCOMES}, "ancestry": anc.superpop,
               "ancestry_method": anc.method, "synthetic": bool(label)}
    envelope = {"skill": SKILL, "version": skill_version(__file__), "summary": summary, "data": data, "disclaimer": DISCLAIMER}
    write_text_lf_atomic(out / "result.json", json.dumps(envelope, indent=2, sort_keys=True, default=str) + "\n")
    extra_files = _write_extras(out, data)
    blocks = glp1_report.build_blocks(data)
    write_text_lf_atomic(out / "report.md", glp1_report.render_markdown(blocks))
    write_text_lf_atomic(out / "report.html", glp1_report.render_html(blocks, assets_dir=out))
    qc = {"input_file": input_path.name, "input_sha256": _sha256(input_path), "format": parsed.fmt, "declared_build": parsed.declared_build,
          "build": vcalls.build, "positions_verified": vcalls.positions_verified, "build_conflict": vcalls.build_conflict,
          "n_calls_read": len(parsed.calls), "n_no_call": parsed.n_no_call, "notes": vcalls.notes,
          "strand": {r: c.strand for r, c in vcalls.calls.items() if c.status == "ok"},
          "strand_flipped": sorted(r for r, c in vcalls.calls.items() if c.strand == "flipped"),
          "call_detail": {r: c.detail for r, c in vcalls.calls.items() if c.detail}}
    write_text_lf_atomic(out / "input_qc.json", json.dumps(qc, indent=2, sort_keys=True) + "\n")
    tables = _write_tables(out, data)
    if write_repro:
        _write_repro(out, [out / "report.md", out / "report.html", out / "result.json", out / "input_qc.json", *tables, *extra_files],
                     repro_args if repro_args is not None else _args_for(input_path, out, person, self_reported_ancestry, ld_provider, min_proxy_r2,
                                                                         gap_map, population_analysis, gap_fixture))
    if live and live["gnomad_differences"]:
        raise glp1_fixtures.ProvenanceMismatch("gnomAD re-fetch disagrees with the pinned fixture: " + "; ".join(live["gnomad_differences"]))
    return data


def _extra_flags(gap_map: bool, population_analysis: bool, gap_fixture: Path | None) -> list:
    a: list = []
    if gap_map:
        a.append("--gap-map")
    if gap_fixture is not None:
        a += ["--gap-map-fixture", ReproPath(Path(gap_fixture), "auto")]
    if population_analysis:
        a.append("--population-analysis")
    return a


def _args_for(input_path: Path, out: Path, person: Person, anc: str | None, ld: str, r2: float, gap_map: bool = False,
              population_analysis: bool = False, gap_fixture: Path | None = None) -> list:
    a: list = ["--input", ReproPath(input_path, "auto"), "--output", ReproPath(out, "output_dir")]
    for flag, val in (("--age", person.age), ("--sex", person.sex), ("--bmi", person.bmi), ("--drug", person.drug),
                      ("--self-reported-ancestry", anc)):
        if val is not None:
            a += [flag, str(val)]
    if person.diabetes is not None:
        a += ["--diabetes", "yes" if person.diabetes else "no"]
    if isinstance(ld, str) and ld != "published":
        a += ["--ld-provider", ld]
    if r2 != 0.8:
        a += ["--min-proxy-r2", str(r2)]
    return a + _extra_flags(gap_map, population_analysis, gap_fixture)


def _extras(verified: dict, gap_map: bool, population_analysis: bool, gap_fixture: Path | None, verify_live: bool, gap_fetcher) -> dict:
    """The optional sections' data. Offline: the saved gnomAD fixture and the saved, dated PubMed search."""
    extra: dict = {}
    if not (gap_map or population_analysis):
        return extra
    gnomad = glp1_fixtures.load_gnomad()
    if gap_map:
        search = glp1_gapmap.load_search_fixture(gap_fixture)
        gm = glp1_gapmap.build_gap_map(verified, gnomad, search)
        if verify_live:
            gm["live_verification"] = glp1_gapmap.verify_quotes_live(search, gap_fetcher or glp1_gapmap.pubmed_efetch)
        extra["gap_map"] = gm
    if population_analysis:
        pa = glp1_popgen.analyse(verified, gnomad)
        pa["figure"] = "figures/population_forest.png"
        extra["population_analysis"] = pa
    return extra


def _write_extras(out: Path, data: dict) -> list[Path]:
    files: list[Path] = []
    if data.get("gap_map"):
        glp1_gapmap.write_csv(data["gap_map"], out / "gap_map.csv")
        files.append(out / "gap_map.csv")
    if data.get("population_analysis"):
        glp1_popgen.write_csv(data["population_analysis"], out / "population_analysis.csv")
        glp1_popgen.forest_figure(data["population_analysis"], out / data["population_analysis"]["figure"])
        files += [out / "population_analysis.csv", out / data["population_analysis"]["figure"]]
    return files


def run_standalone(out: Path, *, gap_map: bool, population_analysis: bool, gap_fixture: Path | None = None, verify_live: bool = False,
                   gap_fetcher=None) -> dict:
    """The two new outputs without a genome. With verify_live only the PubMed quotes are re-checked (sources and gnomAD need a genome run)."""
    out = Path(out)
    _prepare_output(out)
    cur = glp1_sources.load_curation()
    verified = glp1_sources.finalise(glp1_sources.verify_curation(cur, glp1_sources.load_source_texts(cur)))
    data = _extras(verified, gap_map, population_analysis, gap_fixture, verify_live, gap_fetcher)
    files = _write_extras(out, data)
    blocks = glp1_report.standalone_blocks(data)
    write_text_lf_atomic(out / "report.md", glp1_report.render_markdown(blocks))
    write_text_lf_atomic(out / "report.html", glp1_report.render_html(blocks, assets_dir=out))
    summary = {"gap_map": bool(gap_map), "population_analysis": bool(population_analysis), "genotype_analysed": False}
    write_text_lf_atomic(out / "result.json", json.dumps({"skill": SKILL, "version": skill_version(__file__), "summary": summary, "data": data,
                                                          "disclaimer": DISCLAIMER}, indent=2, sort_keys=True, default=str) + "\n")
    _write_repro(out, [out / "report.md", out / "report.html", out / "result.json", *files],
                 ["--output", ReproPath(out, "output_dir")] + _extra_flags(gap_map, population_analysis, gap_fixture))
    return data


def _write_repro(out: Path, files: list[Path], args: list) -> None:
    cmd = ReproCommand(
        script_path=Path("skills/glp1-response/glp1_response.py"), args=args,
        comment="Regenerates every output of this run, then verifies the SHA-256 of each against the recorded checksums.",
        preflight=['ORIG_SUMS="$(mktemp)"', 'cp "$OUTPUT_DIR/reproducibility/checksums.sha256" "$ORIG_SUMS"'])
    script = write_portable_commands_sh(out, cmd, repo_root=REPO_ROOT)
    verify = ['', 'echo "Verifying SHA-256 checksums of the regenerated outputs ..."',
              '( cd "$OUTPUT_DIR" && if command -v sha256sum >/dev/null 2>&1; then sha256sum -c "$ORIG_SUMS"; else shasum -a 256 -c "$ORIG_SUMS"; fi )',
              'echo "OK: every output reproduced byte for byte"']
    write_text_lf_atomic(script, script.read_text() + "\n".join(verify) + "\n")
    write_environment_yml(out, "clawbio-glp1-response", pip_deps=[])
    write_checksums(files, out, anchor=out)


def run_demo(out: Path) -> dict:
    out = Path(out)
    _prepare_output(out)
    scenarios = [
        ("synthetic_all_six", EXAMPLES / "synthetic_all_six_23andme.txt", Person(**DEMO_PERSON), "EUR", SYNTHETIC_LABEL,
         "Synthetic genome that carries all six variants. Ancestry falls back to the stated self-report because the repo's panel cannot infer it."),
        ("synthetic_missing_rs10305420", EXAMPLES / "synthetic_missing_rs10305420_23andme.txt", Person(**DEMO_PERSON), "EUR", SYNTHETIC_LABEL,
         "Synthetic genome without rs10305420: the LD proxy path fires (tags rs9357296 and rs11760106 are present) and is reported with r2."),
        ("george_church", CHURCH, Person(), None, None,
         "The George Church 23andMe reference file (build 36, 2 of the 6 variants): ancestry cannot be inferred and none is self-reported, so the run abstains."),
    ]
    rows, results = [], {}
    for name, path, person, anc, label, blurb in scenarios:
        data = run(path, out / name, person=person, self_reported_ancestry=anc, label=label, write_repro=False)
        results[name] = data
        rows.append([name, blurb] + [data["outcomes"][k]["verdict"] for k in OUTCOMES])
    blocks = [("h", 1, "GLP-1 response: demo (research use only)"),
              ("alert", SYNTHETIC_LABEL),
              ("alert", glp1_report.NOT_A_RECOMMENDATION),
              ("p", "Three runs. The first two use SYNTHETIC genotypes written for this demo. The third is the existing George Church "
                    "23andMe reference file shipped with genome-compare. Open each folder for its own report.md and report.html."),
              ("table", ["Run", "What it shows", "Weight", "HbA1c", "Nausea", "Vomiting"], rows),
              ("h", 2, "How to read the verdicts"),
              ("ul", ["REPORT: a per-person estimate with an interval. RAW_ONLY: genotype and the published effect, no estimate. "
                      "ABSTAIN: nothing estimated. NOT_APPLICABLE: the outcome does not apply to the inputs.",
                      "Side-effect outcomes are RAW_ONLY for carriers because the open text prints no per-SNP confidence interval.",
                      "The Church file abstains for every outcome: ancestry cannot be inferred from it with the repo's panel and none was given.",
                      "In the proxy run the published r2 values are unsigned (no allele phase), so the proxy is reported and not used."]),
              ("h", 2, "Disclaimer"), ("p", DISCLAIMER)]
    write_text_lf_atomic(out / "report.md", glp1_report.render_markdown(blocks))
    write_text_lf_atomic(out / "report.html", glp1_report.render_html(blocks))
    summary = {"synthetic": True, "runs": {n: {k: results[n]["outcomes"][k]["verdict"] for k in OUTCOMES} for n in results}}
    write_text_lf_atomic(out / "result.json", json.dumps({"skill": SKILL, "version": skill_version(__file__), "summary": summary,
                                                          "data": {"runs": sorted(results)}, "disclaimer": DISCLAIMER},
                                                         indent=2, sort_keys=True) + "\n")
    files = [out / "report.md", out / "report.html", out / "result.json"]
    for n in results:
        files += [out / n / f for f in ("report.md", "report.html", "result.json", "input_qc.json",
                                        "tables/variant_calls.tsv", "tables/outcomes.tsv", "tables/population_frequencies.tsv")]
    _write_repro(out, files, ["--demo", "--output", ReproPath(out, "output_dir")])
    return results


def _build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", type=Path, help="23andMe / AncestryDNA raw data (.txt or .gz) or a VCF (.vcf or .vcf.gz)")
    ap.add_argument("--output", type=Path, required=True, help="output directory (must be empty, or a previous glp1-response run)")
    ap.add_argument("--demo", action="store_true", help="run the bundled synthetic genomes and the George Church reference file")
    ap.add_argument("--age", type=int)
    ap.add_argument("--sex", choices=["F", "M"])
    ap.add_argument("--bmi", type=float)
    ap.add_argument("--diabetes", choices=["yes", "no", "unknown"], default="unknown", help="type 2 diabetes status")
    ap.add_argument("--drug", choices=["semaglutide", "tirzepatide"])
    ap.add_argument("--self-reported-ancestry", choices=list(glp1_ancestry.VALID_SELF_REPORT),
                    help="used ONLY if inference from the genotype fails (MID is always honoured: the panel has no such class)")
    ap.add_argument("--min-proxy-r2", type=float, default=0.8, help="r2 floor for using an LD proxy (default 0.8)")
    ap.add_argument("--ld-provider", choices=["published", "1000g"], default="published",
                    help="'1000g' chains to ld-1000g-region-compute (needs plink); otherwise published r2 only")
    ap.add_argument("--gap-map", action="store_true",
                    help="add the sourced evidence-gap table for Arab, Middle Eastern and Gulf populations (writes gap_map.csv); needs no genome")
    ap.add_argument("--population-analysis", action="store_true",
                    help="add effect-allele frequencies across gnomAD groups with ratios, 95% CIs and Hardy-Weinberg expectations "
                         "(writes population_analysis.csv and figures/population_forest.png); needs no genome")
    ap.add_argument("--gap-map-fixture", type=Path, help="a saved PubMed search fixture (default: the newest fixtures/pubmed_gap_search_*.json)")
    ap.add_argument("--verify-live", action="store_true",
                    help="re-fetch the source papers and gnomAD, re-resolve every quote, and fail if gnomAD disagrees with the pinned fixture (network)")
    return ap


def main(argv: list[str] | None = None) -> int:
    ap = _build_parser()
    args = ap.parse_args(argv)
    extras = args.gap_map or args.population_analysis
    if args.demo:
        if extras:
            ap.error("--demo cannot be combined with --gap-map or --population-analysis")
        run_demo(args.output)
        print(f"Demo written to {args.output}")
        return 0
    if not args.input:
        if not extras:
            ap.error("--input is required unless --demo, --gap-map or --population-analysis is given")
        try:
            run_standalone(args.output, gap_map=args.gap_map, population_analysis=args.population_analysis, gap_fixture=args.gap_map_fixture,
                           verify_live=args.verify_live)
        except (ValueError, FileNotFoundError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        print(f"Wrote {args.output / 'report.md'}")
        return 0
    person = Person(age=args.age, sex=args.sex, bmi=args.bmi, drug=args.drug,
                    diabetes={"yes": True, "no": False, "unknown": None}[args.diabetes])
    try:
        run(args.input, args.output, person=person, self_reported_ancestry=args.self_reported_ancestry, ld_provider=args.ld_provider,
            min_proxy_r2=args.min_proxy_r2, verify_live=args.verify_live, gap_map=args.gap_map,
            population_analysis=args.population_analysis, gap_fixture=args.gap_map_fixture)
    except glp1_genotype.GenotypeFileError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except (ValueError, FileNotFoundError) as exc:           # a stale or missing search fixture; anything else keeps its traceback
        if not extras:
            raise
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except glp1_fixtures.ProvenanceMismatch as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote {args.output / 'report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Insulin Evidence Mapper: PubMed human studies -> GEO datasets -> sourced verdicts.

Takes an insulin-resistance research question, searches PubMed for human studies
that link to GEO series, inspects each series' design, sample annotations and
downloadable clinical fields, and writes an evidence table with one verdict per
proposed analysis: READY_TO_ANALYZE, MISSING_INFORMATION or DIFFERENT_QUESTION.
Every verdict carries source links and reasons another researcher can check.

Usage:
    python insulin_evidence_mapper.py --query "insulin resistance euglycemic clamp skeletal muscle" --output out/
    python insulin_evidence_mapper.py --demo --output out/
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import re
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_PROJECT_ROOT = _HERE.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))


def _load_sibling(name):
    spec = importlib.util.spec_from_file_location(name, _HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


iem_assess = _load_sibling("iem_assess")
iem_sources = _load_sibling("iem_sources")

from clawbio.common.checksums import sha256_file  # noqa: E402
from clawbio.common.report import DISCLAIMER, skill_version, write_result_json  # noqa: E402
from clawbio.common.reproducibility import (  # noqa: E402
    ReproCommand, ReproPath, write_checksums, write_environment_yml, write_portable_commands_sh,
)

SKILL_NAME = "insulin-evidence-mapper"
SKILL_VERSION = skill_version(__file__)
DEMO_DIR = _HERE / "examples" / "synthetic_demo"
DEMO_QUESTION = "SYNTHETIC DEMO: insulin resistance, euglycemic clamp, skeletal muscle"
NOVELTY_NOTE = ("These counts describe what this one search returned. They do not establish novelty: "
                "few records is not evidence that a question is unstudied, and this skill makes no novelty "
                "or research-gap claim.")
CSV_COLUMNS = [
    "pmid", "paper_title", "paper_url", "dataset", "dataset_url", "sample_annotations_url", "link_basis",
    "organism", "n_samples", "n_participants", "unit_of_observation", "repeated_measures",
    "insulin_sensitivity_measure", "named_clamp_outcome", "variables_available", "units",
    "sampling_conditions", "complete_participants", "supplementary_files", "analysis", "verdict",
    "reasons", "source_links",
]
_SHORT = {"bmi": "BMI", "triglycerides": "TG", "hdl_cholesterol": "HDL", "clamp_outcome": "clamp outcome"}


# --------------------------------------------------------------------------- rows
def _trim(s: str, n: int = 140) -> str:
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def _measure_text(p: dict) -> str:
    m = p["measure"]
    ev = m["clamp_evidence"] or m["surrogate_evidence"] or m["label_evidence"]
    name = m["primary_name"]
    if not ev:
        return "not stated in GEO fields or abstract"
    return f"{name} [{ev['source']}: \"{_trim(ev['quote'])}\"]"


def _variables_text(p: dict) -> str:
    out = []
    for v in iem_assess.VARIABLES:
        d = p["variables"][v]
        if p["subject_id_complete"]:
            out.append(f"{_SHORT[v]}: {d['n_participants']} participants")
        else:
            out.append(f"{_SHORT[v]}: {d['n_usable_samples']} samples")
    lab = p["variables"]["diagnosis_label"]
    if lab["n_samples"]:
        out.append(f"category label only: {', '.join(lab['key_names'])}")
    return "; ".join(out)


def _units_text(p: dict) -> str:
    parts = [f"{_SHORT[v]} {'/'.join(p['variables'][v]['units'])}" for v in iem_assess.VARIABLES
             if p["variables"][v]["units"]]
    return "; ".join(parts) or "none usable"


def _sampling_text(p: dict) -> str:
    f = "fasting documented" if p["fasting"] else "fasting not found"
    c = "clamp infusion rate documented" if p["clamp_protocol"] else "clamp infusion rate not found"
    return f"{f}; {c}"


def build_rows(collected: dict, analyses: list[str], min_participants: int, curation: dict) -> tuple[list[dict], list[dict]]:
    rows, no_data = [], []
    for paper in collected["papers"]:
        if not paper["datasets"]:
            no_data.append({"pmid": paper["pmid"], "title": paper["title"], "url": paper["url"]})
            continue
        for acc in paper["datasets"]:
            ds = collected["datasets"].get(acc)
            if ds is None:
                continue
            res = iem_assess.assess_all(paper, ds, analyses, min_participants, curation)
            p = res["profile"]
            basis = "PubMed-GEO link (elink pubmed_gds); " + (
                "GEO record also lists this PMID" if paper["pmid"] in ds["gds"].get("pubmedids", [])
                else "GEO record does not list this PMID")
            organism = p["taxon"] or ", ".join(p["organisms"]) or "not stated"
            for v in res["verdicts"]:
                rows.append({
                    "pmid": paper["pmid"], "paper_title": paper["title"], "paper_url": paper["url"],
                    "dataset": acc, "dataset_url": ds["url"], "sample_annotations_url": ds.get("soft_url") or "",
                    "link_basis": basis, "organism": organism, "n_samples": p["n_samples"],
                    "n_participants": p["n_participants"] if p["n_participants"] is not None else "unknown",
                    "unit_of_observation": p["unit_of_observation"],
                    "repeated_measures": p["repeated_measures"],
                    "insulin_sensitivity_measure": _measure_text(p),
                    "named_clamp_outcome": "; ".join(p["measure"]["named_outcomes"]) or "none named",
                    "variables_available": _variables_text(p), "units": _units_text(p),
                    "sampling_conditions": _sampling_text(p),
                    "complete_participants": p["complete_participants"],
                    "supplementary_files": "; ".join(p["supplementary_hint"]) or "none listed",
                    "analysis": v["analysis"], "verdict": v["verdict"],
                    "reasons": v["reasons"], "source_links": v["source_links"], "checks": v["checks"],
                    "accession": acc, "profile": p,
                })
    return rows, no_data


# --------------------------------------------------------------------------- outputs
def _cell(s) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


def _link(text: str, url: str) -> str:
    return f"[{_cell(text)}]({url})" if url else _cell(text)


def write_report(out: Path, collected: dict, rows: list[dict], no_data: list[dict], args, analyses) -> Path:
    s = collected["search"]
    demo = s["source"] == "synthetic_fixture"
    L = ["# Insulin-resistance evidence map", ""]
    if demo:
        L += ["> **SYNTHETIC DEMO.** Every paper, accession, participant and value below is invented to exercise the "
              "skill. Nothing here describes real data.", ""]
    L += [f"**Research question:** {s['query']}", f"**Date of search:** {s['retrieved_at']}",
          f"**Proposed analyses:** " + "; ".join(f"`{a}` ({iem_assess.ANALYSES[a]})" for a in analyses),
          f"**Minimum participants:** {args.min_participants} (the smallest n at which a correlation can be computed; "
          "not a power calculation)", "", "## Search scope", "",
          f"- PubMed query: `{s['pubmed_query']}`",
          f"- Records matching: {s['pubmed_total_matches']}; retrieved and followed: {s['retrieved']}",
          f"- Datasets inspected: {len(collected['datasets'])}; papers with no GEO series: {len(no_data)}",
          f"- {NOVELTY_NOTE}", ""]
    L += ["## Verdict summary", ""]
    for a in analyses:
        c = {k: sum(1 for r in rows if r["analysis"] == a and r["verdict"] == k)
             for k in (iem_assess.READY, iem_assess.MISSING, iem_assess.DIFFERENT)}
        L.append(f"- `{a}`: " + ", ".join(f"{k.replace('_', ' ').lower()}: {v}" for k, v in c.items()))
    L += ["", "## Evidence table", "",
          "| Paper | Dataset | Organism | Insulin-sensitivity measure | Samples / participants | Variables (usable) | Verdict |",
          "|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append("| " + " | ".join([
            _link(f"PMID {r['pmid']}", r["paper_url"]), _link(r["dataset"], r["dataset_url"]), _cell(r["organism"]),
            _cell(r["insulin_sensitivity_measure"]),
            f"{r['n_samples']} samples / {r['n_participants']} participants" + (" (repeated)" if r["repeated_measures"] else ""),
            _cell(r["variables_available"]), f"**{r['verdict']}** (`{r['analysis']}`)"]) + " |")
    L += ["", "The CSV version (`tables/evidence_table.csv`) adds units, sampling conditions, named clamp outcome, "
          "supplementary files and every source link.", "", "## Verdicts and the reasons behind them", ""]
    for r in rows:
        L += [f"### {r['dataset']} · PMID {r['pmid']} · `{r['analysis']}` → **{r['verdict']}**", "",
              f"- Paper: {_link(_trim(r['paper_title'], 110), r['paper_url'])}",
              f"- Dataset: {_link(r['dataset'], r['dataset_url'])}"
              + (f" · sample annotations: {_link('GEO record', r['sample_annotations_url'])}" if r["sample_annotations_url"] else ""),
              f"- Link basis: {r['link_basis']}", ""]
        for c in r["checks"]:
            tag = {"pass": "PASS", "fail": "FAIL", "unknown": "UNKNOWN"}[c["status"]]
            q = f" Source text: “{_trim(c['quote'], 200)}”" if c["quote"] else ""
            L.append(f"- **{tag}** `{c['name']}`: {c['detail']}{q} ({_link('source', c['source_url'])})")
        if r["profile"]["supplementary_hint"]:
            L.append(f"- Supplementary files that may hold clinical fields (listed only; not downloaded, not counted): "
                     + ", ".join(r["profile"]["supplementary_hint"]))
        L.append("")
    if no_data:
        L += ["## Papers with no GEO series", ""] + [f"- {_link('PMID ' + d['pmid'], d['url'])}: {_trim(d['title'], 120)}" for d in no_data] + [""]
    if collected["warnings"]:
        L += ["## Warnings", ""] + [f"- {w}" for w in collected["warnings"]] + [""]
    L += ["## What these verdicts do not do", "",
          "- Individual measurements are never inferred from group averages; mean ± SD, medians and ranges are rejected.",
          "- A diabetes diagnosis or an insulin-resistant/-sensitive category is never treated as a measured insulin sensitivity.",
          "- Repeated biopsies, nuclei and cells are not independent participants; participants are counted from subject identifiers only.",
          "- Units are never guessed from magnitude.",
          "- Supplementary files are listed but not opened, so variables that live only there remain 'missing information'.",
          "- A verdict is only as good as the GEO fields and abstract it cites; the full text may document more "
          "(supply it with `--curation`, which requires a source link and a verbatim quote).", "",
          "---", "", DISCLAIMER, ""]
    path = out / "report.md"
    path.write_text("\n".join(L), encoding="utf-8")
    return path


def write_tables(out: Path, rows: list[dict]) -> list[Path]:
    (out / "tables").mkdir(parents=True, exist_ok=True)
    ev = out / "tables" / "evidence_table.csv"
    with ev.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CSV_COLUMNS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({**r, "reasons": " | ".join(r["reasons"]), "source_links": " ; ".join(r["source_links"])})
    ck = out / "tables" / "verdict_checks.csv"
    with ck.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["pmid", "dataset", "analysis", "verdict", "check", "status", "detail", "source_url", "quote"])
        for r in rows:
            for c in r["checks"]:
                w.writerow([r["pmid"], r["dataset"], r["analysis"], r["verdict"], c["name"], c["status"],
                            c["detail"], c["source_url"], c["quote"]])
    return [ev, ck]


def _public(row: dict) -> dict:
    keep = {k: row[k] for k in CSV_COLUMNS if k not in ("reasons", "source_links")}
    keep.update({"accession": row["accession"], "reasons": row["reasons"], "source_links": row["source_links"],
                 "checks": row["checks"], "profile": row["profile"]})
    return keep


# --------------------------------------------------------------------------- main
def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Map insulin-resistance papers to GEO datasets and judge proposed analyses")
    src = p.add_mutually_exclusive_group()
    src.add_argument("--query", help="Insulin-resistance research question (public text only)")
    src.add_argument("--input", type=Path, help="UTF-8 text file holding the research question")
    p.add_argument("--output", required=True, help="Directory for report, tables, result.json and reproducibility files")
    p.add_argument("--demo", action="store_true", help="Run on the committed SYNTHETIC fixture; no network")
    p.add_argument("--analysis", action="append", choices=list(iem_assess.ANALYSES),
                   help="Proposed analysis to judge (repeatable; default spise-vs-clamp)")
    p.add_argument("--max-papers", type=int, default=20, help=f"Papers to retrieve (default 20, max {iem_sources.MAX_PAPERS})")
    p.add_argument("--max-datasets", type=int, default=25, help="GEO series to download annotations for (default 25)")
    p.add_argument("--min-participants", type=int, default=3, help="Minimum participants with complete data (default 3; at least 3)")
    p.add_argument("--curation", type=Path, help="JSON of full-text attestations; each needs a source link and a verbatim quote")
    return p


def main(argv: list[str] | None = None) -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    parser = _parser()
    args = parser.parse_args(argv)
    if args.min_participants < 3:
        parser.error("--min-participants must be at least 3 (a correlation needs 3 points)")
    if args.max_datasets < 1:
        parser.error("--max-datasets must be positive")
    analyses = list(dict.fromkeys(args.analysis or ["spise-vs-clamp"]))

    input_checksum = ""
    if args.demo:
        question = DEMO_QUESTION
    elif args.query:
        question = args.query.strip()
    elif args.input:
        try:
            question = args.input.expanduser().read_text(encoding="utf-8").strip()
            input_checksum = sha256_file(args.input.expanduser())
        except (OSError, UnicodeError) as exc:
            parser.error(f"Could not read question file: {exc}")
    else:
        parser.error("--query or --input is required unless --demo is set")
    if not question:
        parser.error("The research question must not be blank")

    curation: dict = {}
    if args.curation:
        try:
            curation = iem_assess.validate_curation(json.loads(args.curation.expanduser().read_text(encoding="utf-8")))
        except (OSError, ValueError) as exc:  # json.JSONDecodeError is a ValueError
            parser.error(f"--curation: {exc}")

    out = Path(args.output).expanduser().resolve()
    if (out / "report.md").exists():
        print(f"[warning] Existing output files will be overwritten in {out}", file=sys.stderr)

    source = iem_sources.FixtureSource(DEMO_DIR) if args.demo else iem_sources.LiveSource()
    try:
        collected = source.collect(question, args.max_papers, args.max_datasets)
    except Exception as exc:  # network / parse errors: report and stop; never fabricate
        print(f"Error collecting evidence from {getattr(source, 'name', 'source')}: {exc}", file=sys.stderr)
        sys.exit(1)

    rows, no_data = build_rows(collected, analyses, args.min_participants, curation)
    out.mkdir(parents=True, exist_ok=True)
    report = write_report(out, collected, rows, no_data, args, analyses)
    tables = write_tables(out, rows)
    counts = {k: sum(1 for r in rows if r["verdict"] == k)
              for k in (iem_assess.READY, iem_assess.MISSING, iem_assess.DIFFERENT)}
    result = write_result_json(
        out, SKILL_NAME, SKILL_VERSION,
        summary={"n_rows": len(rows), "verdict_counts": counts, "n_papers": len(collected["papers"]),
                 "n_datasets": len(collected["datasets"]), "analyses": analyses,
                 "synthetic_demo": bool(args.demo)},
        data={"search": collected["search"], "rows": [_public(r) for r in rows], "papers_without_geo": no_data,
              "warnings": collected["warnings"], "min_participants": args.min_participants,
              "curation_file": args.curation.name if args.curation else None, "novelty_note": NOVELTY_NOTE},
        input_checksum=input_checksum,
        datasets={"literature": "PubMed", "series": "GEO"} if not args.demo else {"synthetic": "examples/synthetic_demo"},
    )
    cmd: list = ["--output", ReproPath(out, anchor="output_dir")]
    if args.demo:
        cmd.append("--demo")
    else:
        import shlex
        cmd += ["--query", shlex.quote(question), "--max-papers", str(args.max_papers),
                "--max-datasets", str(args.max_datasets)]
    cmd += ["--min-participants", str(args.min_participants)]
    for a in analyses:
        cmd += ["--analysis", a]
    if args.curation:
        cmd += ["--curation", ReproPath(args.curation.expanduser().resolve(), anchor="auto")]
    command_path = write_portable_commands_sh(out, ReproCommand(
        script_path=Path("skills/insulin-evidence-mapper/insulin_evidence_mapper.py"), args=cmd,
        comment="Replays this evidence map; PubMed and GEO records may have changed since." if not args.demo
        else "Replays the synthetic demo."))
    from importlib.metadata import version
    env = write_environment_yml(out, "clawbio-insulin-evidence", [f"requests=={version('requests')}"],
                                python_version=f"{sys.version_info.major}.{sys.version_info.minor}")
    write_checksums([report, result, *tables, command_path, env], out, anchor=out)
    print(f"{len(rows)} verdict(s): " + ", ".join(f"{k}={v}" for k, v in counts.items()))
    print(f"Reports saved to: {out}")


if __name__ == "__main__":
    main()

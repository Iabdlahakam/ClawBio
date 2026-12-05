#!/usr/bin/env python3
"""Insulin Index Review: surrogate insulin-sensitivity indices and omics markers, checked against the clamp.

Searches PubMed (and PMC full text where open access) for studies that validate surrogate indices (HOMA-IR,
QUICKI, Matsuda, SPISE, TyG, TyG-BMI, METS-IR, TG/HDL-C, Stumvoll, Gutt, OGIS, Avignon) against the
hyperinsulinemic-euglycemic clamp, and for omics markers (proteomic, metabolomic, lipidomic) validated against
the clamp or incident type 2 diabetes. Every extracted value carries a source link and a verbatim quote that is
re-checked against the fetched record. Abstract-only extractions are marked. A formula is never invented: where a
source does not print one, the output says so.

Usage:
    python insulin_index_review.py --demo --output out/
    python insulin_index_review.py --output out/                       # default review, live PubMed
    python insulin_index_review.py --query "QUICKI children" --output out/
"""

from __future__ import annotations

import argparse
import csv
import datetime
import importlib.util
import json
import shlex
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


iir_formulas = _load_sibling("iir_formulas")
iir_extract = _load_sibling("iir_extract")
iir_sources = _load_sibling("iir_sources")
iir_build = _load_sibling("iir_build")

from clawbio.common.checksums import sha256_file  # noqa: E402
from clawbio.common.report import DISCLAIMER, skill_version, write_result_json  # noqa: E402
from clawbio.common.reproducibility import (  # noqa: E402
    ReproCommand, ReproPath, write_checksums, write_environment_yml, write_portable_commands_sh,
)

SKILL_NAME = "insulin-index-review"
SKILL_VERSION = skill_version(__file__)
FIXTURE_DIR = _HERE / "examples" / "fixtures"
INDICES_SCHEMA = "insulin-index-review/indices/1"
DEMO_NOTE = ("**OFFLINE DEMO.** This run reads PubMed abstracts and excerpts of PMC full texts (only the paragraphs "
             "that hold a quoted sentence) saved on {date} in `examples/fixtures`. It sends nothing over the network "
             "and does not search; the live run re-fetches every record in full and re-checks every quote.")
SCOPE_LABEL = {"abstract_only": "abstract only", "pmc_fulltext": "PMC full text"}
TIER_LABEL = {"anthropometric": "anthropometric", "fasting_routine_lab": "fasting routine lab", "insulin": "insulin",
              "ogtt": "OGTT", "omics": "omics", "not_determined": "not determined"}
REPORT_LIMITS = [
    "A value is only as good as the abstract or full text it quotes. Abstract-only values may be missing detail the "
    "full text holds (units, sample sizes, constants); those gaps are reported as 'not stated', never filled in.",
    "No formula is written down unless a retrieved text prints it. Gutt, Stumvoll and OGIS have none here because "
    "their abstracts do not print one and their full texts could not be retrieved.",
    "The HOMA-IR, QUICKI log base, Matsuda units and TyG bracket reading come from open-access papers that cite the "
    "originals. They are marked as secondary sources in the evidence table.",
    "Cost tiers are a ClawBio classification by variable type, not a claim made by the cited papers.",
    "Indices validated against HOMA-IR, an insulin suppression test or an FSIVGTT are listed but flagged: they are "
    "not validated against the clamp.",
    "Candidate sentences from papers outside the curated set are unreviewed. No index or value is assigned to them.",
    "Correlations and AUCs come from different populations, clamp protocols and outcome units, so they are not "
    "ranked against each other here.",
]


# --------------------------------------------------------------------------- helpers
def _cell(s) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


def _link(text, url) -> str:
    return f"[{_cell(text)}]({url})" if url else _cell(text)


def _scope(f: dict) -> str:
    return SCOPE_LABEL.get(f.get("scope"), "") if f else ""


def _val(f: dict) -> str:
    if f is None or f.get("value") is None:
        return "not stated in the source"
    u = f"  {f['units']}" if f.get("units") else ""
    return f"{f['value']}{u}"


def _quote(f: dict) -> str:
    return f"“{_cell(f['quote'])}”" if f and f.get("quote") else ""


# --------------------------------------------------------------------------- report
def _key_prior_section(indices: list[dict], omics: list[dict]) -> list[str]:
    """Entries marked as key prior work, each with its reason, the requested numbers, and every quote and link."""
    marked = [("index", i) for i in indices if i.get("key_prior_work")] + [("omics", o) for o in omics if o.get("key_prior_work")]
    if not marked:
        return []
    L = ["## Key prior work for novelty positioning", "",
         "These entries are marked as key prior work to cite when positioning novelty: published predictors of the clamp "
         "M value. The marking is a ClawBio classification made at the user's request, not a claim made by the cited paper. "
         "Every number below carries its source link and quote.", ""]
    for kind, e in marked:
        kp = e["key_prior_work"]
        reason = kp["reason"]
        if kind == "index":
            v0 = e["validations"][0] if e["validations"] else {}
            L += [f"### {e['name']} (index)", "",
                  f"- Paper: {_link('PMID ' + (v0.get('pmid') or ''), reason.get('source_url'))}, {v0.get('title', '')} "
                  f"({_scope(reason)})"]
        else:
            L += [f"### {e['id']} ({e['layer']})", "",
                  f"- Paper: {_link('PMID ' + e['pmid'], e['paper_url'])}, {e['title']} ({_scope(e['platform'])})"]
        unver = "" if reason.get("quote_verified") else " **(quote not verified)**"
        L.append(f"- Why marked: {_cell(reason.get('value'))}. {_quote(reason)}{unver}")
        if kind == "index":
            fm = e["formula"]
            if fm["status"] == "not_in_source":
                L.append("- Formula: formula not extracted. The abstract names the inputs but prints no equation, and no full "
                         "text could be retrieved; none is recorded.")
            elif fm["status"] in ("extracted", "partial"):
                L.append(f"- Formula ({fm['status']}): {_cell(fm['text'])}. {_quote({'quote': fm['source_quote']})}")
            L.append("- Inputs: " + "; ".join(f"`{v['symbol']}` {_cell(v['name'])}" for v in e["variables"]) + ".")
            if e["variables"] and e["variables"][0].get("listed_as_predictor"):
                L.append(f"  - {_quote(e['variables'][0]['listed_as_predictor'])}")
            for v in e["validations"]:
                for label, key in (("Clamp outcome", "clamp_outcome"), ("Population", "population"), ("n", "n")):
                    f = v[key]
                    extra = " (derived: sum of the group sizes in the quote)" if f.get("derived_from_quote") else ""
                    L.append(f"- {label}: {_cell(_val(f)).rstrip('.')}{extra}. {_quote(f)}")
                for s in v["statistics"]:
                    L.append(f"- {s['name']} = {s['value']}. {_quote(s)}")
        else:
            L.append(f"- Platform: {_cell(e['platform']['value'])}. {_quote(e['platform'])}")
            L.append(f"- Population: {_cell(e['population']['value'])}. {_quote(e['population'])}")
            L.append(f"- n: {e['n']['value']} (derived: sum of the group sizes in the quote). {_quote(e['n'])}"
                     if e["n"].get("derived_from_quote") else f"- n: {e['n']['value']}. {_quote(e['n'])}")
            for s in e["performance"]:
                L.append(f"- {s['name']} = {s['value']}. {_quote(s)}")
        L += ["", f"_{_cell(kp['basis'])}_", ""]
    return L


def write_report(out: Path, ctx: dict) -> Path:
    indices, omics, rows, cands = ctx["indices"], ctx["omics"], ctx["rows"], ctx["candidates"]
    L = ["# Insulin index review: surrogate indices and omics markers against the clamp", ""]
    if ctx["demo"]:
        L += [f"> {DEMO_NOTE.format(date=ctx['retrieved'])}", ""]
    L += [f"**Records retrieved:** {ctx['retrieved']}",
          f"**Mode:** {'offline demo (saved records)' if ctx['demo'] else 'live PubMed / Europe PMC search'}", ""]
    if ctx["queries"]:
        L += ["## Search scope", "", f"- Index query: `{ctx['queries']['indices']}`",
              f"- Omics query: `{ctx['queries']['omics']}`",
              f"- Records returned by the searches: {len(ctx['search_pmids'])}; "
              f"outside the curated set (candidates below): {len(ctx['search_pmids']) - len(ctx['curated_pmids'] & set(ctx['search_pmids']))}", ""]
    n_unver = ctx["unverified"]
    n_abs = sum(1 for r in rows if r["scope"] == "abstract_only" and r["value"] != "")
    n_pmc = sum(1 for r in rows if r["scope"] == "pmc_fulltext" and r["value"] != "")
    L += ["## Summary", "",
          f"- {len(indices)} indices and {len(omics)} omics marker sets, {len([r for r in rows if r['value'] != ''])} extracted values.",
          f"- Source scope of those values: {n_abs} from an abstract only, {n_pmc} from a PMC full text.",
          f"- Quotes not found verbatim in their record: **{n_unver}**." + (" Those rows are marked unverified and their formulas withheld." if n_unver else ""),
          f"- Formulas extracted: {sum(1 for i in indices if i['formula']['status'] == 'extracted')}; "
          f"partial: {sum(1 for i in indices if i['formula']['status'] == 'partial')}; "
          f"not in any retrievable source: {sum(1 for i in indices if i['formula']['status'] == 'not_in_source')}; "
          f"unverified: {sum(1 for i in indices if i['formula']['status'] == 'unverified')}.",
          f"- Indices with at least one clamp validation: {sum(1 for i in indices if i['clamp_validated'])} of {len(indices)}.",
          f"- Marked as key prior work for novelty positioning: {sum(1 for e in indices + omics if e.get('key_prior_work'))} "
          "(next section).", ""]
    L += _key_prior_section(indices, omics)

    # formulas
    L += ["## Formulas", "",
          "| Index | Formula as printed | Machine-readable (`indices.json`) | Scope | Source |", "|---|---|---|---|---|"]
    for i in indices:
        fm = i["formula"]
        if fm["status"] in ("extracted", "partial", "unverified"):
            printed = _quote({"quote": fm["source_quote"]})
            expr = f"`{fm['expression']}`" if fm["expression"] else f"withheld ({fm['status']})"
            sec = "" if fm["source_is_original_paper"] in (True, None) else " (secondary source)"
            L.append(f"| {_cell(i['name'])} | {printed} | {expr} | {SCOPE_LABEL.get(fm['scope'], '')}{sec} | {_link(fm['source'], fm['source_url'])} |")
    L.append("")
    for i in indices:
        fm = i["formula"]
        if fm["status"] == "not_in_source":
            note = fm["transcription_note"] if fm["transcription_note"] and fm["transcription_note"] != "No formula is recorded." else ""
            L.append(f"- **{i['name']}**: formula not extracted. The abstract names its inputs but prints no equation, and no "
                     f"full text was retrievable. Nothing was written from memory. {note}".rstrip())
        elif fm["status"] == "partial":
            L.append(f"- **{i['name']}**: partial formula only. {fm['transcription_note']}")
        elif fm["status"] == "unverified":
            L.append(f"- **{i['name']}**: the quoted formula was not found verbatim in the fetched record, so it is withheld.")
    L += [""]
    for i in indices:
        fm = i["formula"]
        if fm["transcription_note"] and fm["status"] == "extracted":
            L.append(f"- **{i['name']}** note: {fm['transcription_note']}")
        if fm.get("unit_quote"):
            L.append(f"  - Units / constants: {_quote({'quote': fm['unit_quote']})} ({_link(fm['unit_source'], texts_url(ctx, fm['unit_source']))})")
    L.append("")

    # variables
    L += ["## Variables, stated rationale and cost tier", "",
          "Cost tier is a ClawBio classification by variable type (anthropometric, fasting routine lab, insulin, OGTT, omics). "
          "It is not a claim made by the cited papers. A rationale is shown only when the source states one.", "",
          "| Index | Variable | Unit | Cost tier | Stated rationale |", "|---|---|---|---|---|"]
    for i in indices:
        for v in i["variables"]:
            u = _val(v["unit"]) if v["unit"].get("value") is not None else "not stated"
            r = _quote(v["rationale"]) if v["rationale"].get("value") is not None else "not stated in the source"
            L.append(f"| {_cell(i['name'])} | `{v['symbol']}` {_cell(v['name'])} | {_cell(u)} | {TIER_LABEL[v['cost_tier']]} | {r} |")
    L.append("")
    for i in indices:
        if i.get("index_rationale"):
            L.append(f"- **{i['name']}** (index-level rationale): {_quote(i['index_rationale'])}")
    L += [""]

    # validations
    L += ["## Validation against the clamp", ""]
    for i in indices:
        L += [f"### {i['name']}", ""]
        for v in i["validations"]:
            tag = "validated against the clamp" if v["clamp_validated"] else "**NOT validated against the clamp**"
            L.append(f"- {_link('PMID ' + v['pmid'], v['comparator_evidence']['source_url'])}, {v['title']} ({SCOPE_LABEL.get(v['comparator_evidence']['scope'], '')}): {tag}.")
            L.append(f"  - Comparator: {v['comparator']}. {_quote(v['comparator_evidence'])}")
            for label, key in (("Clamp outcome", "clamp_outcome"), ("Population", "population"), ("n", "n")):
                f = v[key]
                if f.get("value") is None:
                    L.append(f"  - {label}: not stated in the source ({f.get('searched', 'abstract')}).")
                else:
                    extra = " (derived: sum of the group sizes in the quote)" if f.get("derived_from_quote") else ""
                    shown = _cell(_val(f)).rstrip(".")
                    L.append(f"  - {label}: {shown}{extra}. {_quote(f)}")
            for s in v["statistics"]:
                L.append(f"  - {s['name']} = {s['value']}. {_quote(s)}")
        L.append("")

    # omics
    L += ["## Omics markers", "",
          "| Layer | Marker(s) | Platform | Outcome | n | Performance | Scope | Source |", "|---|---|---|---|---|---|---|---|"]
    for o in omics:
        outcome = {"clamp": "clamp", "incident_t2d": "incident type 2 diabetes",
                   "clamp_and_t2d_prediction": "clamp and type 2 diabetes prediction"}[o["outcome_type"]]
        perf = "; ".join(f"{s['name']} = {s['value']}" for s in o["performance"])
        scopes = sorted({SCOPE_LABEL[s] for s in [o["markers"]["scope"], o["platform"]["scope"], o["n"]["scope"]]})
        L.append(f"| {o['layer']} | {_cell(o['markers']['value'])} | {_cell(o['platform']['value'])} | {outcome} | "
                 f"{o['n']['value']} | {_cell(perf)} | {', '.join(scopes)} | {_link('PMID ' + o['pmid'], o['paper_url'])} |")
    L.append("")
    for o in omics:
        L += [f"### {o['id']} ({o['layer']})", "", f"- Markers: {_quote(o['markers'])}", f"- Platform: {_quote(o['platform'])} ({_scope(o['platform'])})"]
        if o["clamp_outcome"]:
            L.append(f"- Clamp outcome: {_cell(_val(o['clamp_outcome']))}. {_quote(o['clamp_outcome'])}")
        L.append(f"- Population: {_quote(o['population'])}")
        for s in o["performance"]:
            L.append(f"- {s['name']} = {s['value']}. {_quote(s)}")
        L.append("")

    if cands:
        L += ["## Candidate sentences from papers outside the curated set (unreviewed)", "",
              "Each is a whole sentence copied from an abstract. No index, value or formula was assigned.", ""]
        for r in cands:
            L.append(f"- {_link('PMID ' + r['pmid'], r['source_url'])} ({r['field']}): “{_cell(r['quote'])}”")
        L.append("")
    if ctx["warnings"]:
        L += ["## Warnings", ""] + [f"- {w}" for w in ctx["warnings"]] + [""]
    L += ["## What this review does not do", ""] + [f"- {t}" for t in REPORT_LIMITS] + ["", "---", "", DISCLAIMER, ""]
    path = out / "report.md"
    path.write_text("\n".join(L), encoding="utf-8")
    return path


def texts_url(ctx: dict, source_id: str) -> str:
    return (ctx["texts"].get(source_id) or {}).get("url", "")


def write_csv(out: Path, rows: list[dict]) -> Path:
    path = out / "evidence_table.csv"
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=iir_build.CSV_COLUMNS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return path


def write_indices_json(out: Path, ctx: dict) -> Path:
    doc = {
        "schema": INDICES_SCHEMA,
        "generated_by": f"{SKILL_NAME} {SKILL_VERSION}",
        "records_retrieved": ctx["retrieved"],
        "mode": "demo" if ctx["demo"] else "live",
        "cost_tier_basis": ctx["curated"].get("cost_tier_basis"),
        "indices": ctx["indices"],
        "omics_markers": ctx["omics"],
        "warnings": ctx["warnings"],
        "disclaimer": DISCLAIMER,
    }
    path = out / "indices.json"
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    return path


# --------------------------------------------------------------------------- main
def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Review surrogate insulin-sensitivity indices and omics markers against the clamp")
    src = p.add_mutually_exclusive_group()
    src.add_argument("--query", help="Optional extra PubMed terms that narrow the index search (public text only)")
    src.add_argument("--input", type=Path, help="UTF-8 text file holding the optional extra PubMed terms")
    p.add_argument("--output", required=True, help="Directory for report.md, evidence_table.csv, indices.json, result.json")
    p.add_argument("--demo", action="store_true", help="Run on the committed saved records; no network")
    p.add_argument("--max-papers", type=int, default=40, help=f"PubMed records to inspect per query (default 40, max {iio_max()})")
    p.add_argument("--curation", type=Path, help="JSON of extra curated entries; every value needs a source and a verbatim quote")
    return p


def iio_max() -> int:
    return iir_sources.MAX_PAPERS


def main(argv: list[str] | None = None) -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    parser = _parser()
    args = parser.parse_args(argv)
    if args.max_papers < 1:
        parser.error("--max-papers must be positive")

    question, input_checksum = "", ""
    if args.query:
        question = args.query.strip()
    elif args.input:
        try:
            question = args.input.expanduser().read_text(encoding="utf-8").strip()
            input_checksum = sha256_file(args.input.expanduser())
        except (OSError, UnicodeError) as exc:
            parser.error(f"Could not read the query file: {exc}")

    curated = iir_build.load_curated()
    if args.curation:
        try:
            extra = iir_build.validate_curation(json.loads(args.curation.expanduser().read_text(encoding="utf-8")))
            curated = iir_build.merge_curation(curated, extra)
        except (OSError, ValueError) as exc:  # json.JSONDecodeError is a ValueError
            parser.error(f"--curation: {exc}")

    out = Path(args.output).expanduser().resolve()
    if (out / "report.md").exists():
        print(f"[warning] Existing output files will be overwritten in {out}", file=sys.stderr)

    warnings: list[str] = []
    queries, search_pmids = None, []
    source = iir_sources.FixtureSource(FIXTURE_DIR) if args.demo else iir_sources.LiveSource()
    curated_pmids = {k.split(":", 1)[1] for k in curated["sources"] if k.startswith("pubmed:")}
    candidate_records: dict[str, dict] = {}
    try:
        if not args.demo:
            queries = iir_sources.build_pubmed_queries(question)
            for key in ("indices", "omics"):
                for pmid in source.search_pmids(queries[key], args.max_papers):
                    if pmid not in search_pmids:
                        search_pmids.append(pmid)
            new = [p for p in search_pmids if p not in curated_pmids]
            candidate_records = source.fetch_records(new) if new else {}
        texts = iir_build.resolve_sources(curated, source)
    except Exception as exc:  # network / parse errors: report and stop; never fabricate
        print(f"Error collecting evidence from {getattr(source, 'name', 'source')}: {exc}", file=sys.stderr)
        sys.exit(1)

    warnings += [f"Fetch: {e}" for e in getattr(source, "errors", [])]
    problems = iir_build.verify(curated, texts)
    warnings += [f"Verification: {p}" for p in problems]
    rows = iir_build.evidence_rows(curated, texts)
    cand_rows = iir_build.candidate_rows(candidate_records, curated_pmids) if candidate_records else []
    indices = iir_build.build_indices(curated, texts)
    omics = iir_build.build_omics(curated, texts)
    unverified = sum(1 for r in rows if r["value"] != "" and not r["quote_verified"])
    retrieved = curated["retrieved"] if args.demo else datetime.date.today().isoformat()

    ctx = {"curated": curated, "texts": texts, "indices": indices, "omics": omics, "rows": rows + cand_rows,
           "candidates": cand_rows, "warnings": warnings, "unverified": unverified, "demo": bool(args.demo),
           "retrieved": retrieved, "queries": queries, "search_pmids": search_pmids, "curated_pmids": curated_pmids}
    out.mkdir(parents=True, exist_ok=True)
    report = write_report(out, ctx)
    csv_path = write_csv(out, rows + cand_rows)
    indices_path = write_indices_json(out, ctx)
    status_counts = {s: sum(1 for i in indices if i["formula"]["status"] == s)
                     for s in ("extracted", "partial", "not_in_source", "unverified")}
    valued = [r for r in rows if r["value"] != ""]
    result = write_result_json(
        out, SKILL_NAME, SKILL_VERSION,
        summary={"n_indices": len(indices), "n_omics": len(omics), "n_values": len(valued),
                 "n_abstract_only_values": sum(1 for r in valued if r["scope"] == "abstract_only"),
                 "n_pmc_fulltext_values": sum(1 for r in valued if r["scope"] == "pmc_fulltext"),
                 "n_candidates": len(cand_rows), "formula_status": status_counts,
                 "unverified_quotes": unverified, "demo": bool(args.demo)},
        data={"records_retrieved": retrieved, "queries": queries, "n_search_hits": len(search_pmids),
              "warnings": warnings, "curation_file": args.curation.name if args.curation else None,
              "outputs": ["report.md", "evidence_table.csv", "indices.json"]},
        input_checksum=input_checksum,
        datasets={"literature": "PubMed / Europe PMC"} if not args.demo else {"saved_records": "examples/fixtures"},
    )
    cmd: list = ["--output", ReproPath(out, anchor="output_dir")]
    if args.demo:
        cmd.append("--demo")
    else:
        if question:
            cmd += ["--query", shlex.quote(question)]
        cmd += ["--max-papers", str(args.max_papers)]
    if args.curation:
        cmd += ["--curation", ReproPath(args.curation.expanduser().resolve(), anchor="auto")]
    command_path = write_portable_commands_sh(out, ReproCommand(
        script_path=Path("skills/insulin-index-review/insulin_index_review.py"), args=cmd,
        comment="Replays this review; PubMed records may have changed since." if not args.demo else "Replays the offline demo."))
    from importlib.metadata import version
    env = write_environment_yml(out, "clawbio-insulin-index-review", [f"requests=={version('requests')}"],
                                python_version=f"{sys.version_info.major}.{sys.version_info.minor}")
    write_checksums([report, csv_path, indices_path, result, command_path, env], out, anchor=out)
    print(f"{len(indices)} indices, {len(omics)} omics marker sets, {len(valued)} values; "
          f"unverified quotes: {unverified}; candidates: {len(cand_rows)}")
    print(f"Reports saved to: {out}")


if __name__ == "__main__":
    main()

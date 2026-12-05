#!/usr/bin/env python3
"""Insulin Evidence Mapper: PubMed human studies -> GEO datasets -> sourced verdicts.

Takes an insulin-resistance research question, searches PubMed for human studies
that link to GEO series, inspects each series' design and sample annotations, and
writes an evidence table with one verdict per proposed analysis (an index from
insulin-index-review's indices.json against the clamp, or against FSIVGTT Si as a
labelled secondary reference): READY_TO_ANALYZE, MISSING_INFORMATION or
DIFFERENT_QUESTION. It also searches Zenodo, Figshare, Dryad, dbGaP, BioLINCC and
paper supplements, opens supplementary tables, flags omics data and incident-diabetes
follow-up, and can keep openly licensed individual-level datasets (--download-open).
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

import requests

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
iem_indices = _load_sibling("iem_indices")
iem_repos = _load_sibling("iem_repos")
iem_tables = _load_sibling("iem_tables")
iem_omics = _load_sibling("iem_omics")
iem_inspect = _load_sibling("iem_inspect")
iem_download = _load_sibling("iem_download")

from clawbio.common.checksums import sha256_file  # noqa: E402
from clawbio.common.report import DISCLAIMER, skill_version, write_result_json  # noqa: E402
from clawbio.common.reproducibility import (  # noqa: E402
    ReproCommand, ReproPath, write_checksums, write_environment_yml, write_portable_commands_sh,
)

DEFAULT_ANALYSIS = "spise-vs-clamp"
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
    "sampling_conditions", "complete_participants", "supplementary_files", "analysis", "index", "reference",
    "verdict", "reasons", "source_links",
]
_SHORT = {"bmi": "BMI", "triglycerides": "TG", "hdl_cholesterol": "HDL", "fasting_glucose": "glucose",
          "fasting_insulin": "insulin", "clamp_outcome": "clamp outcome", "fsivgtt_si": "FSIVGTT Si (not clamp)"}


# --------------------------------------------------------------------------- rows
def _trim(s: str, n: int = 140) -> str:
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def _measure_text(p: dict, reference: str = "clamp") -> str:
    m = p["measure"]
    ev = m["clamp_evidence"] or m["surrogate_evidence"] or m["label_evidence"]
    name = m["primary_name"]
    if reference == "fsivgtt" and m["ivgtt_evidence"]:
        ev, name = m["ivgtt_evidence"], "FSIVGTT / minimal model (secondary reference, not a clamp)"
    if not ev:
        return "not stated in GEO fields or abstract"
    return f"{name} [{ev['source']}: \"{_trim(ev['quote'])}\"]"


def _variables_text(p: dict, required) -> str:
    out = []
    for v in required:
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
    parts = [f"{_SHORT[v]} {'/'.join(p['variables'][v]['units'])}" for v in p["need"]
             if p["variables"][v]["units"]]
    return "; ".join(parts) or "none usable"


def _sampling_text(p: dict, reference: str = "clamp") -> str:
    f = "fasting documented" if p["fasting"] else "fasting not found"
    if reference == "fsivgtt":
        return f
    c = "clamp infusion rate documented" if p["clamp_protocol"] else "clamp infusion rate not found"
    return f"{f}; {c}"


def build_rows(collected: dict, analyses: list[str], min_participants: int, curation: dict,
               indices: dict) -> tuple[list[dict], list[dict], list[dict]]:
    """(verdict rows, papers without GEO series, omics rows). Verdicts come from iem_assess; omics flags once per dataset."""
    rows, no_data, omics_rows, seen = [], [], [], set()
    for paper in collected["papers"]:
        if not paper["datasets"]:
            no_data.append({"pmid": paper["pmid"], "title": paper["title"], "url": paper["url"]})
            continue
        for acc in paper["datasets"]:
            ds = collected["datasets"].get(acc)
            if ds is None:
                continue
            res = iem_assess.assess_all(paper, ds, analyses, min_participants, curation, indices)
            p0 = res["profile"]
            basis = "PubMed-GEO link (elink pubmed_gds); " + (
                "GEO record also lists this PMID" if paper["pmid"] in ds["gds"].get("pubmedids", [])
                else "GEO record does not list this PMID")
            organism = p0["taxon"] or ", ".join(p0["organisms"]) or "not stated"
            flags = iem_omics.omics_flags(paper, ds, p0["n_participants"])
            if (paper["pmid"], acc) not in seen:
                seen.add((paper["pmid"], acc))
                omics_rows.append({"pmid": paper["pmid"], "paper_url": paper["url"], "dataset": acc,
                                   "dataset_url": ds["url"], **flags})
            for v in res["verdicts"]:
                p = v["profile"]
                ref = v["reference"]
                if ref == "clamp":
                    outcomes = "; ".join(p["measure"]["named_outcomes"]) or "none named"
                else:
                    outcomes = "FSIVGTT Si (not a clamp outcome)" if (
                        p["measure"]["si_outcome_evidence"] or p["variables"]["fsivgtt_si"]["key_names"]) else "none named"
                rows.append({
                    "pmid": paper["pmid"], "paper_title": paper["title"], "paper_url": paper["url"],
                    "dataset": acc, "dataset_url": ds["url"], "sample_annotations_url": ds.get("soft_url") or "",
                    "link_basis": basis, "organism": organism, "n_samples": p["n_samples"],
                    "n_participants": p["n_participants"] if p["n_participants"] is not None else "unknown",
                    "unit_of_observation": p["unit_of_observation"],
                    "repeated_measures": p["repeated_measures"],
                    "insulin_sensitivity_measure": _measure_text(p, ref),
                    "named_clamp_outcome": outcomes,
                    "variables_available": _variables_text(p, v["required"]), "units": _units_text(p),
                    "sampling_conditions": _sampling_text(p, ref),
                    "complete_participants": p["complete_participants"],
                    "supplementary_files": "; ".join(p["supplementary_hint"]) or "none listed",
                    "analysis": v["analysis"], "index": v["index_id"], "reference": ref,
                    "reference_label": v["reference_label"], "verdict": v["verdict"],
                    "reasons": v["reasons"], "source_links": v["source_links"], "checks": v["checks"],
                    "accession": acc, "profile": p, "required": v["required"], "unreadable": v["unreadable"],
                })
    return rows, no_data, omics_rows


# --------------------------------------------------------------------------- repositories and supplements
class _CachingFetch:
    """Fetch each URL once; the same bytes serve inspection and, if asked, the download."""

    def __init__(self, inner):
        self.inner, self.cache = inner, {}

    def __call__(self, url, max_bytes):
        if url not in self.cache:
            self.cache[url] = self.inner(url, max_bytes)
        data = self.cache[url]
        if len(data) > max_bytes:
            raise ValueError("file exceeds the size limit")
        return data


def collect_other_sources(args, collected: dict, question: str, analyses: list[str], indices: dict, fetch):
    """Search the other repositories and paper supplements, then open what may be opened."""
    warnings: list[str] = []
    if args.demo:
        client = iem_repos.FixtureRepos(DEMO_DIR)
    else:
        client = iem_repos.RepoClient()
    records: list[dict] = []
    searched, failed = [], []
    if args.repositories:
        res = client.search(question, tuple(args.repositories), args.max_repo_records)
        records += res["records"]
        warnings += res["warnings"]
        searched, failed = res["repositories_searched"], res["repositories_failed"]
    for ref in getattr(args, "include_mendeley", None) or []:
        try:
            rec = client.mendeley_dataset(ref)
        except (requests.RequestException, ValueError) as exc:
            warnings.append(f"Mendeley dataset {ref}: {type(exc).__name__}: {str(exc)[:160]}; it was not assessed")
            continue
        if all(r["accession"] != rec["accession"] for r in records):
            records.append(rec)
    supplements_checked = 0
    if args.supplements:
        papers = [{"pmid": p["pmid"], "title": p["title"], "url": p["url"]} for p in collected["papers"]]
        sup = client.supplements(papers, args.max_papers)
        records += sup["records"]
        warnings += sup["warnings"]
        supplements_checked = len(papers[:args.max_papers])
    geo_records = []
    for ds in collected["datasets"].values():
        r = iem_inspect.geo_supplement_record(ds)
        if r:
            geo_records.append(r)
    inspected = iem_inspect.inspect_records(records + geo_records, fetch, analyses, indices, args.min_participants)
    return {"records": records, "inspected": inspected, "warnings": warnings, "repositories_searched": searched,
            "repositories_failed": failed, "supplements_checked": supplements_checked}


# --------------------------------------------------------------------------- outputs
def _cell(s) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


def _link(text: str, url: str) -> str:
    return f"[{_cell(text)}]({url})" if url else _cell(text)


def _verdict_cell(r: dict) -> str:
    extra = ", FSIVGTT reference, not a clamp" if r["reference"] == "fsivgtt" else ""
    return f"**{r['verdict']}** (`{r['analysis']}`{extra})"


def _lic(l: dict | None) -> str:
    if not l or not l.get("text"):
        return "none stated"
    return _link(l["text"], l["url"]) if l.get("url") else _cell(l["text"])


_LEVEL = {"yes": "yes", "no": "no", "unverified": "unverified (no subject identifier)", "not_opened": "not opened"}


def write_report(out: Path, collected: dict, rows: list[dict], no_data: list[dict], args, analyses,
                 omics_rows: list[dict], other: dict, downloads: dict | None, indices_meta: dict,
                 plan: list[dict]) -> Path:
    s = collected["search"]
    demo = s["source"] == "synthetic_fixture"
    L = ["# Insulin-resistance evidence map", ""]
    if demo:
        L += ["> **SYNTHETIC DEMO.** Every paper, accession, participant and value below is invented to exercise the "
              "skill. Nothing here describes real data.", ""]
    L += [f"**Research question:** {s['query']}", f"**Date of search:** {s['retrieved_at']}",
          "**Proposed analyses:** " + "; ".join(f"`{a['analysis']}` ({a['name']} versus {a['reference_label']})" for a in plan),
          f"**Minimum participants:** {args.min_participants} (the smallest n at which a correlation can be computed; "
          "not a power calculation)", "", "## Search scope", "",
          f"- PubMed query: `{s['pubmed_query']}`",
          f"- Records matching: {s['pubmed_total_matches']}; retrieved and followed: {s['retrieved']}",
          f"- Datasets inspected: {len(collected['datasets'])}; papers with no GEO series: {len(no_data)}",
          f"- Other repositories searched: {', '.join(other['repositories_searched']) or 'none'}"
          + (f"; **not searched (failed): {', '.join(other['repositories_failed'])}**" if other["repositories_failed"] else ""),
          f"- Papers whose supplementary files were looked up: {other['supplements_checked']}",
          f"- {NOVELTY_NOTE}", ""]
    L += ["## Required variables, read from indices.json", "",
          f"Source: {_cell(indices_meta['generated_by'] or 'indices.json')}, records retrieved "
          f"{indices_meta['records_retrieved'] or 'date not stated'} ({indices_meta['source']}). "
          "No index is defined in this skill; each analysis asks for the variables listed for it there.", "",
          "| Analysis | Index | Variables needed on the same participants | Not readable by this skill | Reference |", "|---|---|---|---|---|"]
    for a in plan:
        un = "; ".join(f"{u['symbol']} ({u['reason']})" for u in a["unreadable"]) or "none"
        L.append(f"| `{a['analysis']}` | {_cell(a['name'])} | {_cell(', '.join(_SHORT[v] for v in a['required']))} | "
                 f"{_cell(un)} | {_cell(a['reference_label'])} |")
    L += ["", "## Verdict summary", ""]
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
            _cell(r["variables_available"]), _verdict_cell(r)]) + " |")
    L += ["", "The CSV version (`tables/evidence_table.csv`) adds units, sampling conditions, named clamp outcome, "
          "supplementary files and every source link.", "", "## Verdicts and the reasons behind them", ""]
    for r in rows:
        L += [f"### {r['dataset']} · PMID {r['pmid']} · `{r['analysis']}` → **{r['verdict']}**", "",
              f"- Paper: {_link(_trim(r['paper_title'], 110), r['paper_url'])}",
              f"- Dataset: {_link(r['dataset'], r['dataset_url'])}"
              + (f" · sample annotations: {_link('GEO record', r['sample_annotations_url'])}" if r["sample_annotations_url"] else ""),
              f"- Reference: {r['reference_label']}" + ("" if r["reference"] == "clamp" else
                                                       " — **secondary reference: results are not clamp results**"),
              f"- Link basis: {r['link_basis']}", ""]
        for c in r["checks"]:
            tag = {"pass": "PASS", "fail": "FAIL", "unknown": "UNKNOWN"}[c["status"]]
            q = f" Source text: “{_trim(c['quote'], 200)}”" if c["quote"] else ""
            L.append(f"- **{tag}** `{c['name']}`: {c['detail']}{q} ({_link('source', c['source_url'])})")
        if r["profile"]["supplementary_hint"]:
            L.append("- GEO supplementary files (opened and assessed separately; see the repositories section): "
                     + ", ".join(r["profile"]["supplementary_hint"]))
        L.append("")
    if omics_rows:
        L += ["## Omics data and incident-diabetes follow-up", "",
              "Flags describe what the GEO record and abstract state. `not_found` means not stated in the text checked; "
              "it is not evidence that no follow-up exists.", "",
              "| Dataset | Omics present | Layer | Platform | Samples / participants | Incident-diabetes follow-up |", "|---|---|---|---|---|---|"]
        for o in omics_rows:
            f = o["incident_diabetes_followup"]
            fu = f"**{f['status']}**" + (f": “{_trim(f['quote'], 120)}” ({_link('source', f['source_url'])})" if f.get("quote") else "")
            pl = o["platform"]
            plat = "; ".join(x for x in [pl["data_type"] or "", ", ".join(pl["gpl"])] if x) or "not stated"
            L.append(f"| {_link(o['dataset'], o['dataset_url'])} | {'yes' if o['omics_present'] else 'no'} | "
                     f"{_cell(', '.join(o['layers']) or 'n/a')} | {_cell(plat)} | "
                     f"{o['n_samples']} samples / {o['n_participants'] if o['n_participants'] is not None else 'unknown'} participants | {_cell(fu)} |")
        L.append("")
    L += ["## Other repositories and supplementary tables", "",
          "Zenodo, Figshare and Dryad deposits and paper supplements are opened only when access is open and the licence is open "
          "(CC0, CC BY, CC BY-SA, ODC-By, ODbL, PDDL). dbGaP and BioLINCC are listed but never opened: they need an access "
          "application. A table counts as individual-level only with a subject identifier and individual numeric values. "
          "These findings do not change any GEO verdict above.", ""]
    if other["inspected"]:
        L += ["| Repository | Record | Access | Licence | Individual-level data | Omics (metadata) | Incident-diabetes follow-up (metadata) | Per analysis |",
              "|---|---|---|---|---|---|---|---|"]
        for e in other["inspected"]:
            per = "; ".join(f"`{a}`: {v['status']} ({v['complete_participants']} complete)" for a, v in e["by_analysis"].items()) \
                or (e["note"] or "not opened")
            fl = e["omics"]
            fu = fl["incident_diabetes_followup"]["status"]
            L.append(f"| {_cell(e['repository'])} | {_link(e['accession'], e['url'])}: {_cell(_trim(e['title'], 70))} | "
                     f"{_cell(e['access'])} | {_lic(e['license'])} | {_LEVEL[e['individual_level']]} | "
                     f"{_cell(', '.join(fl['layers']) or 'none stated')} | {fu} | {_cell(_trim(per, 200))} |")
        L.append("")
        for e in other["inspected"]:
            opened = [f for f in e["files"] if f["opened"]]
            if opened or e["note"]:
                L.append(f"- {e['accession']}: " + ("; ".join(
                    f"{f['name']} → " + ", ".join(f"{t['table']}{' [' + t['sheet'] + ']' if t.get('sheet') else ''}: {t['status']}"
                                                  for t in f["tables"]) for f in opened) if opened else e["note"]))
        L.append("")
    else:
        L += ["No repository records or supplementary files were retrieved in this run.", ""]
    if downloads is not None:
        L += ["## Downloaded datasets", "",
              f"Kept under `{downloads['display_root']}` (openly licensed, open access, individual-level). "
              "Licence, source URL, file URL, SHA-256 and download date are in each `provenance.json`.", ""]
        if downloads["downloaded"]:
            L += ["| Accession | Repository | Licence | Source | Downloaded | Files | Participants |", "|---|---|---|---|---|---|---|"]
            for d in downloads["downloaded"]:
                L.append(f"| {_cell(d['accession'])} | {_cell(d['repository'])} | {_lic(d['license'])} | {_link('record', d['source_url'])} | "
                         f"{d['download_date']} | {_cell(', '.join(f['name'] for f in d['files']))} | "
                         f"{max((f['individual_level']['n_participants'] or 0) for f in d['files'])} |")
        else:
            L.append("Nothing met every condition in this run.")
        L.append("")
    if no_data:
        L += ["## Papers with no GEO series", ""] + [f"- {_link('PMID ' + d['pmid'], d['url'])}: {_trim(d['title'], 120)}" for d in no_data] + [""]
    warnings = collected["warnings"] + other["warnings"]
    if warnings:
        L += ["## Warnings", ""] + [f"- {w}" for w in warnings] + [""]
    L += ["## What these verdicts do not do", "",
          "- Individual measurements are never inferred from group averages; mean ± SD, mean (SD), medians and ranges are rejected.",
          "- A diabetes diagnosis or an insulin-resistant/-sensitive category is never treated as a measured insulin sensitivity.",
          "- FSIVGTT / minimal-model Si is a secondary reference and is never reported as a clamp result.",
          "- Repeated biopsies, nuclei and cells are not independent participants; participants are counted from subject identifiers only.",
          "- Units are never guessed from magnitude.",
          "- A GEO verdict rests on GEO fields and the abstract only. Supplementary tables and other repositories are assessed "
          "in their own section and do not upgrade a GEO verdict.",
          "- Data that need an access application (dbGaP, BioLINCC, restricted or embargoed records) are listed, never downloaded.",
          "- A verdict is only as good as the GEO fields and abstract it cites; the full text may document more "
          "(supply it with `--curation`, which requires a source link and a verbatim quote).", "",
          "---", "", DISCLAIMER, ""]
    path = out / "report.md"
    path.write_text("\n".join(L), encoding="utf-8")
    return path


def write_tables(out: Path, rows: list[dict], omics_rows: list[dict], other: dict) -> list[Path]:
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
    om = out / "tables" / "omics_flags.csv"
    with om.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["source", "accession", "url", "omics_present", "layers", "data_type", "platform_ids", "n_samples",
                    "n_participants", "incident_diabetes_followup", "followup_quote", "followup_source_url"])
        for o in omics_rows:
            f = o["incident_diabetes_followup"]
            w.writerow(["GEO", o["dataset"], o["dataset_url"], o["omics_present"], ";".join(o["layers"]),
                        o["platform"]["data_type"] or "", ";".join(o["platform"]["gpl"]), o["n_samples"],
                        "" if o["n_participants"] is None else o["n_participants"], f["status"], f.get("quote") or "",
                        f.get("source_url") or ""])
        for e in other["inspected"]:
            fl = e["omics"]
            f = fl["incident_diabetes_followup"]
            w.writerow([e["repository"], e["accession"], e["url"], fl["omics_present"], ";".join(fl["layers"]),
                        fl["platform"]["data_type"] or "", "", "", "" if fl["n_participants"] is None else fl["n_participants"],
                        f["status"], f.get("quote") or "", f.get("source_url") or ""])
    ds = out / "tables" / "data_sources.csv"
    with ds.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["repository", "accession", "title", "url", "access", "license", "license_open", "individual_level",
                    "downloadable", "analysis", "status", "complete_participants", "missing_columns", "reference", "note"])
        for e in other["inspected"]:
            lic = e["license"] or {}
            base = [e["repository"], e["accession"], e["title"], e["url"], e["access"], lic.get("text", ""),
                    lic.get("open", False), e["individual_level"], e["downloadable"]]
            if not e["by_analysis"]:
                w.writerow(base + ["", "", "", "", "", e["note"]])
            for a, v in e["by_analysis"].items():
                w.writerow(base + [a, v["status"], v["complete_participants"], ";".join(v["missing_columns"]),
                                   v["reference_label"], v["reason"]])
    return [ev, ck, om, ds]


def _public(row: dict) -> dict:
    keep = {k: row[k] for k in CSV_COLUMNS if k not in ("reasons", "source_links")}
    keep.update({"accession": row["accession"], "reasons": row["reasons"], "source_links": row["source_links"],
                 "checks": row["checks"], "profile": row["profile"], "reference_label": row["reference_label"],
                 "required": row["required"], "unreadable": row["unreadable"]})
    return keep


# --------------------------------------------------------------------------- main
def _display_path(path: Path) -> str:
    """How a directory is named in reports: as given if relative, relative to the cwd if inside it, else its name."""
    if not path.is_absolute():
        return str(path)
    try:
        return str(path.resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return path.name


def _repo_list(value: str) -> list[str]:
    v = (value or "").strip().lower()
    if v in ("", "all"):
        return list(iem_repos.REPOSITORIES)
    if v == "none":
        return []
    names = [x.strip() for x in v.split(",") if x.strip()]
    bad = [n for n in names if n not in iem_repos.REPOSITORIES]
    if bad:
        raise ValueError(f"unknown repository: {', '.join(bad)} (known: {', '.join(iem_repos.REPOSITORIES)}, all, none)")
    return names


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Map insulin-resistance papers to GEO datasets and other public data, and judge proposed analyses")
    src = p.add_mutually_exclusive_group()
    src.add_argument("--query", help="Insulin-resistance research question (public text only)")
    src.add_argument("--input", type=Path, help="UTF-8 text file holding the research question")
    p.add_argument("--output", required=True, help="Directory for report, tables, result.json and reproducibility files")
    p.add_argument("--demo", action="store_true", help="Run on the committed SYNTHETIC fixture; no network")
    p.add_argument("--analysis", action="append",
                   help="Analysis '<index>-vs-clamp' or '<index>-vs-fsivgtt' (repeatable; any index in indices.json; "
                        f"default {DEFAULT_ANALYSIS}). FSIVGTT is a secondary reference, not a clamp")
    p.add_argument("--indices", type=Path, help="insulin-index-review indices.json (default: insulin-index-review's offline demo output)")
    p.add_argument("--repositories", default="all", help="Comma list of zenodo,figshare,dryad,dbgap,biolincc,mendeley,niddk; 'all' (default) or 'none'")
    p.add_argument("--include-mendeley", action="append", metavar="DOI_OR_URL",
                   help="Also assess this Mendeley Data dataset (DOI, dataset URL or id; repeatable), e.g. 10.17632/9z7ncwvxnz")
    p.add_argument("--max-repo-records", type=int, default=10, help="Records to read per repository (default 10)")
    p.add_argument("--no-supplements", dest="supplements", action="store_false", help="Skip the papers' supplementary files")
    p.add_argument("--download-open", type=Path, metavar="DIR",
                   help="Keep openly licensed, open-access, individual-level datasets under DIR/<accession>/ with licence, "
                        "source URL and download date (opt-in; never fetches anything that needs an access application)")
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
    if args.max_repo_records < 1:
        parser.error("--max-repo-records must be positive")
    try:
        args.repositories = _repo_list(args.repositories)
        args.include_mendeley = list(dict.fromkeys(iem_repos.mendeley_id(r) for r in args.include_mendeley or []))
    except ValueError as exc:
        parser.error(str(exc))

    try:
        if args.indices:
            indices = iem_indices.load_indices(args.indices)
            indices_meta = iem_indices._meta(indices, f"--indices {args.indices.name}")
        else:
            indices, indices_meta = iem_indices.default_indices()
    except ValueError as exc:
        parser.error(f"indices.json: {exc}")
    analyses = list(dict.fromkeys(args.analysis or [DEFAULT_ANALYSIS]))
    plan = []
    for a in analyses:
        try:
            index, ref = iem_indices.parse_analysis(a, indices)
        except ValueError as exc:
            parser.error(str(exc))
        req = iem_indices.requirements(index)
        plan.append({"analysis": a, "index_id": index["id"], "name": index.get("name", index["id"]), "reference": ref,
                     "reference_label": iem_indices.reference_label(ref),
                     "required": req["mapped"] + [iem_assess.REFERENCE_OUTCOME[ref]], "unreadable": req["unmapped"]})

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

    rows, no_data, omics_rows = build_rows(collected, analyses, args.min_participants, curation, indices)

    fetch = _CachingFetch(iem_repos.fixture_fetch(DEMO_DIR) if args.demo else iem_download.http_fetch)
    other = collect_other_sources(args, collected, question, analyses, indices, fetch)
    downloads = None
    if args.download_open:
        dest = Path(args.download_open).expanduser()
        display = _display_path(dest)
        keep = [r for r in other["records"]]
        downloads = iem_download.download_open_individual_level(keep, dest, fetch=fetch, min_participants=args.min_participants,
                                                                display_root=display)
        iem_download.write_summary(dest, downloads)
        downloads["display_root"] = display

    out.mkdir(parents=True, exist_ok=True)
    report = write_report(out, collected, rows, no_data, args, analyses, omics_rows, other, downloads, indices_meta, plan)
    tables = write_tables(out, rows, omics_rows, other)
    counts = {k: sum(1 for r in rows if r["verdict"] == k)
              for k in (iem_assess.READY, iem_assess.MISSING, iem_assess.DIFFERENT)}
    result = write_result_json(
        out, SKILL_NAME, SKILL_VERSION,
        summary={"n_rows": len(rows), "verdict_counts": counts, "n_papers": len(collected["papers"]),
                 "n_datasets": len(collected["datasets"]), "analyses": analyses,
                 "synthetic_demo": bool(args.demo), "n_repository_records": len(other["inspected"]),
                 "n_individual_level_sources": sum(1 for e in other["inspected"] if e["individual_level"] == "yes"),
                 "n_downloaded": len(downloads["downloaded"]) if downloads else 0},
        data={"search": collected["search"], "rows": [_public(r) for r in rows], "papers_without_geo": no_data,
              "warnings": collected["warnings"] + other["warnings"], "min_participants": args.min_participants,
              "curation_file": args.curation.name if args.curation else None, "novelty_note": NOVELTY_NOTE,
              "indices_source": indices_meta, "analysis_plan": plan, "omics": omics_rows,
              "other_sources": {"repositories_searched": other["repositories_searched"],
                                "repositories_failed": other["repositories_failed"],
                                "supplements_checked": other["supplements_checked"], "records": other["inspected"]},
              "downloads": downloads},
        input_checksum=input_checksum,
        datasets={"literature": "PubMed", "series": "GEO",
                  "repositories": "Zenodo, Figshare, Dryad, Mendeley Data, dbGaP, BioLINCC, NIDDK Central Repository, Europe PMC"}
        if not args.demo else {"synthetic": "examples/synthetic_demo"},
    )
    cmd: list = ["--output", ReproPath(out, anchor="output_dir")]
    if args.demo:
        cmd.append("--demo")
    else:
        import shlex
        cmd += ["--query", shlex.quote(question), "--max-papers", str(args.max_papers),
                "--max-datasets", str(args.max_datasets)]
    cmd += ["--min-participants", str(args.min_participants), "--max-repo-records", str(args.max_repo_records),
            "--repositories", ",".join(args.repositories) or "none"]
    if not args.supplements:
        cmd.append("--no-supplements")
    for a in analyses:
        cmd += ["--analysis", a]
    for ref in args.include_mendeley:
        cmd += ["--include-mendeley", ref]
    if args.indices:
        cmd += ["--indices", ReproPath(args.indices.expanduser().resolve(), anchor="auto")]
    if args.curation:
        cmd += ["--curation", ReproPath(args.curation.expanduser().resolve(), anchor="auto")]
    command_path = write_portable_commands_sh(out, ReproCommand(
        script_path=Path("skills/insulin-evidence-mapper/insulin_evidence_mapper.py"), args=cmd,
        comment=("Replays this evidence map; PubMed, GEO and repository records may have changed since. "
                 "--download-open is not replayed: see the provenance.json files it wrote.") if not args.demo
        else "Replays the synthetic demo."))
    from importlib.metadata import version
    env = write_environment_yml(out, "clawbio-insulin-evidence", [f"requests=={version('requests')}"],
                                python_version=f"{sys.version_info.major}.{sys.version_info.minor}")
    write_checksums([report, result, *tables, command_path, env], out, anchor=out)
    print(f"{len(rows)} verdict(s): " + ", ".join(f"{k}={v}" for k, v in counts.items()))
    if other["inspected"]:
        print(f"{len(other['inspected'])} repository/supplement record(s); individual-level data: "
              f"{sum(1 for e in other['inspected'] if e['individual_level'] == 'yes')}")
    if downloads is not None:
        print(f"Downloaded {len(downloads['downloaded'])} dataset(s) to {downloads['display_root']}")
    print(f"Reports saved to: {out}")


if __name__ == "__main__":
    main()

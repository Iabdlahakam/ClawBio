"""iem_inspect.py: open the data files of repository records and judge them against each analysis.

For every record (Zenodo, Figshare, Dryad, dbGaP, BioLINCC, paper supplements, GEO supplementary files) this
module decides whether its files may be opened, opens the tables, and reports per analysis how many participants
have every variable that analysis needs, read from indices.json.

Opening follows the same access rules as downloading: records that are controlled, by request, restricted or
not openly licensed are listed with the reason and never fetched. The one exception is GEO's own supplementary
files (`inspect_only` records): they are public but carry no explicit licence, so they are opened to look and are
never kept.

Public surface: inspect_records, geo_supplement_record
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import requests

MAX_INSPECT_BYTES = 25 * 1024 * 1024
RANK = {"individual_complete": 5, "individual_partial": 4, "individual_no_subject_id": 3, "too_few_rows": 2,
        "summary_table": 1, "no_usable_values": 0, "no_mapped_columns": 0}
_GEO_TABLE = re.compile(r"\.(csv|tsv|txt|xlsx)(\.gz)?$", re.I)
# Only files that can plausibly hold participant variables are opened. Expression matrices (counts, normalised
# data) cannot, and are often hundreds of MB.
_GEO_CLINICAL = re.compile(r"clinical|pheno|metadata|meta[_-]?data|patient|subject|participant|demograph|sample[_-]?info|"
                           r"annotation|covariate|trait|\.xlsx$", re.I)


def _sibling(name: str):
    if name not in sys.modules:
        here = Path(__file__).resolve().parent
        spec = importlib.util.spec_from_file_location(name, here / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def geo_supplement_record(ds: dict) -> dict | None:
    """Pseudo-record for the table-like supplementary files of a GEO series (opened to look, never kept)."""
    repos = _sibling("iem_repos")
    files = []
    for u in ds.get("series", {}).get("supplementary_files", []):
        name = u.rsplit("/", 1)[-1]
        if not _GEO_TABLE.search(name) or re.search(r"_RAW\.tar|filelist\.txt", name, re.I) \
                or not _GEO_CLINICAL.search(name):
            continue
        url = re.sub(r"^ftp://", "https://", u)
        base = name[:-3] if name.lower().endswith(".gz") else name
        files.append({"name": name, "size": None, "ext": base.rsplit(".", 1)[-1].lower(), "url": url, "md5": ""})
    if not files:
        return None
    return {"repository": "GEO supplementary files", "accession": f"geo-supplement:{ds['accession']}",
            "title": f"Supplementary files of {ds['accession']}", "url": ds["url"],
            "license": repos.classify_license(""), "access": "open", "description": "", "files": files,
            "inspect_only": True}


def _eligible(rec: dict) -> list[dict]:
    repos = _sibling("iem_repos")
    if rec.get("inspect_only"):
        return [f for f in rec.get("files", []) if f.get("ext") in repos.DATA_EXTENSIONS and f.get("url")]
    return repos.downloadable_files(rec)


def inspect_records(records: list[dict], fetch, analyses: list[str], indices: dict, min_participants: int = 3,
                    max_bytes: int = MAX_INSPECT_BYTES) -> list[dict]:
    repos, tables = _sibling("iem_repos"), _sibling("iem_tables")
    dl = _sibling("iem_download")
    ix, assess, omics = _sibling("iem_indices"), _sibling("iem_assess"), _sibling("iem_omics")
    plans = []
    for a in analyses:
        index, ref = ix.parse_analysis(a, indices)
        req = ix.requirements(index)
        plans.append((a, index, ref, req, tuple(req["mapped"]) + (assess.REFERENCE_OUTCOME[ref],)))
    out = []
    for rec in records:
        entry = {"repository": rec["repository"], "accession": rec["accession"], "title": rec.get("title", ""),
                 "url": rec.get("url", ""), "access": rec.get("access"), "license": rec.get("license"),
                 "downloadable": bool(repos.downloadable_files(rec)), "files": [], "by_analysis": {},
                 "individual_level": "not_opened", "note": "", "omics": omics.record_flags(rec)}
        files = _eligible(rec)
        if not files:
            entry["note"] = dl.not_downloadable_reason(rec) if not rec.get("inspect_only") else "no table files listed"
            if rec.get("files"):
                entry["files"] = [{"name": f["name"], "size": f.get("size"), "opened": False,
                                   "note": "not opened: " + entry["note"], "tables": []} for f in rec["files"]]
            out.append(entry)
            continue
        all_tables = []
        for f in files:
            fe = {"name": f["name"], "size": f.get("size"), "opened": False, "note": "", "tables": []}
            try:
                data = fetch(f["url"], max_bytes)
                parsed = tables.read_tables(f["name"], data)
                fe["opened"] = True
            except (ValueError, requests.RequestException) as exc:
                fe["note"] = f"not opened: {exc}"
                entry["files"].append(fe)
                continue
            if not parsed:
                fe["note"] = "no table found in this file"
            for t in parsed:
                base = tables.analyse_table(t, (), min_participants)
                fe["tables"].append({"table": t["name"], "sheet": t.get("sheet"), "n_rows": base["n_rows"],
                                     "individual_level": base["individual_level"], "status": base["status"],
                                     "subject_column": base["subject_column"], "n_participants": base["n_participants"]})
                all_tables.append((f["name"], t, base))
            entry["files"].append(fe)
        levels = [b["individual_level"] for _, _, b in all_tables]
        if "yes" in levels:
            entry["individual_level"] = "yes"
        elif "unverified" in levels:
            entry["individual_level"] = "unverified"
        elif levels:
            entry["individual_level"] = "no"
        if entry["individual_level"] == "not_opened":
            entry["note"] = "; ".join(f["note"] for f in entry["files"] if f["note"]) or "no file could be opened"
        for a, index, ref, req, need in plans:
            best = None
            for fname, t, _ in all_tables:
                res = tables.analyse_table(t, need, min_participants)
                key = (RANK[res["status"]], res["complete_participants"])
                if best is None or key > best[0]:
                    best = (key, fname, res)
            if best is None:
                continue
            _, fname, res = best
            entry["by_analysis"][a] = {
                "status": res["status"], "reason": res["reason"], "file": fname, "table": res["table"],
                "complete_participants": res["complete_participants"], "n_participants": res["n_participants"],
                "missing_columns": [v for v in need if not res["columns"].get(v, {}).get("n_usable")],
                "index_id": index["id"],
                "reference": ref, "reference_label": ix.reference_label(ref), "required": list(need),
                "unreadable": req["unmapped"]}
        out.append(entry)
    return out

"""iem_download.py: keep openly licensed, individual-level datasets and record where they came from.

The rules, in the order they are applied to every repository record:

1. Never fetch a record whose access is not open (embargoed, restricted, controlled, by request) or whose
   licence is not open. dbGaP and BioLINCC records are therefore never fetched.
2. Fetch only data-table files (csv, tsv, txt, xlsx, zip), each under a size limit.
3. Open the file. Keep it only if a table in it is individual-level (subject identifier, enough participants,
   individual numeric values). Group summaries are discarded.
4. Never overwrite a file that is already there with different content. A file whose SHA-256 differs from the one
   the repository lists for it (Mendeley lists one per file) is discarded.
5. Record the licence, source URL, file URL, SHA-256 and download date next to the data (provenance.json) and
   list every kept dataset in SUMMARY.md and SUMMARY.csv.

Public surface: download_open_individual_level, write_summary, safe_path, http_fetch
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

MAX_BYTES = 50 * 1024 * 1024
_HEADERS = {"User-Agent": "clawbio-insulin-evidence-mapper/0.2"}


def _sibling(name: str):
    if name not in sys.modules:
        here = Path(__file__).resolve().parent
        spec = importlib.util.spec_from_file_location(name, here / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def safe_path(root: Path, accession: str, name: str) -> Path:
    """root/<sanitised accession>/<sanitised file name>; never outside root."""
    acc = re.sub(r"[^A-Za-z0-9._-]+", "_", accession).strip("._") or "record"
    fname = Path(name.replace("\\", "/")).name
    fname = re.sub(r"[^A-Za-z0-9._ -]+", "_", fname).strip(". ") or "file"
    return Path(root) / acc / fname


def http_fetch(url: str, max_bytes: int = MAX_BYTES) -> bytes:
    """GET over https with a size cap. Raises ValueError for oversize or non-https, requests errors otherwise."""
    if not url.lower().startswith("https://"):
        raise ValueError("only https downloads are allowed")
    with requests.get(url, headers=_HEADERS, timeout=60, stream=True, allow_redirects=True) as r:
        r.raise_for_status()
        if not r.url.lower().startswith("https://"):
            raise ValueError("download redirected to a non-https URL")
        if int(r.headers.get("Content-Length") or 0) > max_bytes:
            raise ValueError("file exceeds the size limit")
        buf = bytearray()
        for chunk in r.iter_content(1 << 16):
            buf += chunk
            if len(buf) > max_bytes:
                raise ValueError("file exceeds the size limit")
    return bytes(buf)


def not_downloadable_reason(rec: dict) -> str:
    if rec.get("access") != "open":
        return f"access is '{rec.get('access')}': " + (rec.get("access_note") or "not open; no application is made by this skill")
    lic = rec.get("license") or {}
    if not lic.get("open"):
        return f"licence is not open ({lic.get('reason', 'unknown')}; text: '{lic.get('text', '')}')"
    return "no data-table files (csv, tsv, txt, xlsx, zip) are listed"


def download_open_individual_level(records: list[dict], dest_root, fetch=None, today: str | None = None,
                                   max_bytes: int = MAX_BYTES, min_participants: int = 3,
                                   display_root: str = "data/public") -> dict:
    repos = _sibling("iem_repos")
    tables = _sibling("iem_tables")
    fetch = fetch or http_fetch
    today = today or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    dest_root = Path(dest_root)
    downloaded, skipped = [], []
    for rec in records:
        files = repos.downloadable_files(rec)
        if not files:
            skipped.append({"accession": rec["accession"], "repository": rec["repository"],
                            "reason": not_downloadable_reason(rec)})
            continue
        kept = []
        for f in files:
            base = {"accession": rec["accession"], "repository": rec["repository"], "file": f["name"]}
            try:
                data = fetch(f["url"], max_bytes)
                parsed = tables.read_tables(f["name"], data)
            except (ValueError, requests.RequestException) as exc:
                skipped.append({**base, "reason": f"could not be fetched or opened: {exc}"})
                continue
            listed = (f.get("sha256") or "").lower()
            if listed and hashlib.sha256(data).hexdigest() != listed:
                skipped.append({**base, "reason": "checksum does not match the SHA-256 the repository lists for this file"})
                continue
            analyses = [tables.analyse_table(t, (), min_participants) for t in parsed]
            yes = [a for a in analyses if a["individual_level"] == "yes"]
            if not yes:
                why = "; ".join(sorted({f"{a['status']}: {a['reason']}" for a in analyses})) or "no table found"
                skipped.append({**base, "reason": f"not individual-level ({why})"})
                continue
            target = safe_path(dest_root, rec["accession"], f["name"])
            sha = hashlib.sha256(data).hexdigest()
            if target.exists():
                if hashlib.sha256(target.read_bytes()).hexdigest() != sha:
                    skipped.append({**base, "reason": f"{target.name} already exists with different content; not overwritten"})
                    continue
                status = "already present (identical)"
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                status = "downloaded"
            best = max(yes, key=lambda a: a["n_participants"] or 0)
            kept.append({"name": target.name, "size": len(data), "sha256": sha, "file_url": f["url"], "status": status,
                         "individual_level": {"table": best["table"], "sheet": best.get("sheet"),
                                              "n_participants": best["n_participants"],
                                              "subject_column": best["subject_column"],
                                              "columns": {k: v["column"] for k, v in best["columns"].items()}}})
        if kept:
            first = safe_path(dest_root, rec["accession"], "x").parent
            prov_path = first / "provenance.json"
            prov = {"accession": rec["accession"], "repository": rec["repository"], "title": rec["title"],
                    "source_url": rec["url"], "license": {"text": rec["license"]["text"], "url": rec["license"]["url"]},
                    "download_date": today, "files": kept}
            if prov_path.exists():
                try:
                    old = json.loads(prov_path.read_text(encoding="utf-8"))
                    names = {k["name"] for k in kept}
                    prov["files"] = [k for k in old.get("files", []) if k["name"] not in names] + kept
                    prov["download_date"] = old.get("download_date", today) if all(
                        k["status"].startswith("already") for k in kept) else today
                except (OSError, ValueError):
                    pass
            prov_path.write_text(json.dumps(prov, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            downloaded.append({**{k: prov[k] for k in ("accession", "repository", "title", "source_url", "license",
                                                       "download_date")},
                               "directory": f"{display_root}/{first.name}", "files": kept})
    return {"downloaded": downloaded, "skipped": skipped, "download_date": today}


def write_summary(dest_root, result: dict) -> list[Path]:
    root = Path(dest_root)
    root.mkdir(parents=True, exist_ok=True)
    cols = ["accession", "repository", "title", "license", "license_url", "source_url", "download_date", "files",
            "n_participants", "directory"]
    rows = []
    for d in result["downloaded"]:
        rows.append({"accession": d["accession"], "repository": d["repository"], "title": d["title"],
                     "license": d["license"]["text"], "license_url": d["license"]["url"], "source_url": d["source_url"],
                     "download_date": d["download_date"], "files": "; ".join(f["name"] for f in d["files"]),
                     "n_participants": max((f["individual_level"]["n_participants"] or 0) for f in d["files"]),
                     "directory": d["directory"]})
    csv_path = root / "SUMMARY.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    L = ["# Openly licensed individual-level datasets", "",
         "Only open-access, openly licensed files whose tables are individual-level were kept. Nothing that needs an "
         "access application (dbGaP, BioLINCC, restricted or embargoed records) was downloaded.", ""]
    if rows:
        L += ["| Accession | Repository | Licence | Source | Downloaded | Files | Participants | Directory |", "|---|---|---|---|---|---|---|---|"]
        for r in rows:
            lic = f"[{r['license']}]({r['license_url']})" if r["license_url"] else r["license"]
            L.append(f"| {r['accession']} | {r['repository']} | {lic} | {r['source_url']} | {r['download_date']} | "
                     f"{r['files']} | {r['n_participants']} | `{r['directory']}` |".replace("\n", " "))
    else:
        L.append("No dataset met all the conditions in this run.")
    if result["skipped"]:
        L += ["", "## Not downloaded", "", "| Accession | File | Reason |", "|---|---|---|"]
        for s in result["skipped"]:
            L.append(f"| {s['accession']} | {s.get('file', '')} | {s['reason']} |".replace("\n", " "))
    md_path = root / "SUMMARY.md"
    md_path.write_text("\n".join(L) + "\n", encoding="utf-8")
    return [csv_path, md_path]

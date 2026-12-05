"""iem_tables.py: open supplementary tables and decide whether they hold individual-level data.

Reads CSV, TSV, TXT, XLSX, ZIP (of those) and .gz (of CSV/TSV/TXT) with the standard library only. A table is
individual-level only when it has a subject identifier, at least the minimum number of rows, and individual
numeric values: group summaries (mean (SD), mean ± SD, ranges) never count, units are never guessed, and
participants are counted from the subject identifier, never from rows.

Public surface:
    read_tables(name, data, max_uncompressed=...) -> [{"name","sheet","header","rows","truncated"}]
    analyse_table(table, need, min_participants) -> dict
"""

from __future__ import annotations

import csv
import gzip
import importlib.util
import io
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

MAX_UNCOMPRESSED = 100 * 1024 * 1024
MAX_ROWS = 50_000
MAX_COLS = 400
_TEXT_EXT = {"csv", "tsv", "txt"}
_NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
       "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}


def _assess():
    if "iem_assess" not in sys.modules:
        here = Path(__file__).resolve().parent
        spec = importlib.util.spec_from_file_location("iem_assess", here / "iem_assess.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["iem_assess"] = mod
        spec.loader.exec_module(mod)
    return sys.modules["iem_assess"]


# --------------------------------------------------------------------------- reading
def _ext(name: str) -> str:
    n = name.lower()
    if n.endswith(".gz"):
        n = n[:-3]
    return n.rsplit(".", 1)[-1] if "." in n else ""


def _find_header(rows: list[list[str]]) -> int:
    for i, r in enumerate(rows[:30]):
        cells = [c for c in r if c.strip()]
        if len(cells) >= 2:
            numeric = sum(1 for c in cells if re.fullmatch(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", c.strip()))
            if numeric <= len(cells) / 2:
                return i
    return 0


def _table(name: str, sheet: str | None, rows: list[list[str]]) -> dict:
    rows = [r[:MAX_COLS] for r in rows if any(c.strip() for c in r)]
    if not rows:
        return {"name": name, "sheet": sheet, "header": [], "rows": [], "truncated": False}
    h = _find_header(rows)
    body = rows[h + 1:]
    return {"name": name, "sheet": sheet, "header": [c.strip() for c in rows[h]], "rows": body[:MAX_ROWS],
            "truncated": len(body) > MAX_ROWS}


def _read_text(name: str, data: bytes) -> list[dict]:
    text = data.decode("utf-8-sig", errors="replace")
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if not lines:
        return []
    first = lines[0]
    delim = max(("\t", ",", ";"), key=first.count)
    rows = [r for r in csv.reader(io.StringIO("\n".join(lines)), delimiter=delim)]
    return [_table(name, None, rows)]


def _col_index(ref: str) -> int:
    letters = re.match(r"[A-Z]+", ref).group(0)
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n - 1


def _read_xlsx(name: str, data: bytes, max_uncompressed: int) -> list[dict]:
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as exc:
        raise ValueError(f"{name}: not a valid .xlsx file") from exc
    if sum(i.file_size for i in z.infolist()) > max_uncompressed:
        raise ValueError(f"{name}: too large when uncompressed")
    try:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", _NS):
                shared.append("".join(t.text or "" for t in si.iter(f"{{{_NS['m']}}}t")))
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        target = {r.get("Id"): r.get("Target") for r in rels}
        out = []
        for sh in wb.find("m:sheets", _NS):
            rid = sh.get(f"{{{_NS['r']}}}id")
            path = target.get(rid, "")
            path = path.lstrip("/") if path.startswith("/") else "xl/" + path
            if path not in z.namelist():
                continue
            rows: list[list[str]] = []
            for _, row in ET.iterparse(io.BytesIO(z.read(path)), events=("end",)):
                if row.tag != f"{{{_NS['m']}}}row":
                    continue
                cells: dict[int, str] = {}
                for c in row.findall("m:c", _NS):
                    idx = _col_index(c.get("r", "A1"))
                    if idx >= MAX_COLS:
                        continue
                    t = c.get("t")
                    if t == "inlineStr":
                        val = "".join(x.text or "" for x in c.iter(f"{{{_NS['m']}}}t"))
                    else:
                        v = c.find("m:v", _NS)
                        val = (v.text or "") if v is not None else ""
                        if t == "s" and val.isdigit() and int(val) < len(shared):
                            val = shared[int(val)]
                    cells[idx] = val
                row.clear()
                if cells:
                    rows.append([cells.get(i, "") for i in range(max(cells) + 1)])
                if len(rows) > MAX_ROWS + 50:
                    break
            out.append(_table(name, sh.get("name"), rows))
        return out
    except ET.ParseError as exc:
        raise ValueError(f"{name}: could not parse the workbook XML") from exc


def read_tables(name: str, data: bytes, max_uncompressed: int = MAX_UNCOMPRESSED) -> list[dict]:
    """Tables inside one file. Raises ValueError for unsupported, corrupt or oversize input."""
    if name.lower().endswith(".gz"):
        try:
            data = gzip.decompress(data) if len(data) <= max_uncompressed else b""
        except OSError as exc:
            raise ValueError(f"{name}: not a valid gzip file") from exc
    ext = _ext(name)
    if len(data) > max_uncompressed:
        raise ValueError(f"{name}: too large")
    if ext in _TEXT_EXT:
        return _read_text(name, data)
    if ext == "xlsx":
        return _read_xlsx(name, data, max_uncompressed)
    if ext == "zip":
        try:
            z = zipfile.ZipFile(io.BytesIO(data))
        except zipfile.BadZipFile as exc:
            raise ValueError(f"{name}: not a valid zip file") from exc
        if sum(i.file_size for i in z.infolist()) > max_uncompressed:
            raise ValueError(f"{name}: too large when uncompressed")
        out = []
        for info in z.infolist():
            if info.is_dir() or _ext(info.filename) not in _TEXT_EXT | {"xlsx"} or info.filename.startswith("__MACOSX"):
                continue
            out.extend(read_tables(info.filename, z.read(info), max_uncompressed))
        return out
    raise ValueError(f"{name}: unsupported file type '.{ext}' (opened: csv, tsv, txt, xlsx, zip)")


# --------------------------------------------------------------------------- analysis
_ID_HEADER = re.compile(r"^(id|ids|sample|sample id|sampleid|record|record id|participant|subject|patient|donor|"
                        r"individual|volunteer|case|person)( id| identifier| number| no| code| name)?$", re.I)
_PAREN_SUMMARY = re.compile(r"^\s*[-+]?\d+(?:\.\d+)?\s*\(\s*[-+]?\d+(?:\.\d+)?\s*(?:%|-|–|to)?\s*[-+]?\d*(?:\.\d+)?\s*\)\s*$")
_MISSING = {"", "na", "n/a", "nd", "none", "null", "-", "unknown", "nan", "not available", "missing"}


def analyse_table(table: dict, need: tuple[str, ...] | list[str], min_participants: int = 3) -> dict:
    """Is this table individual-level, and how many participants have every variable in `need`?

    individual_level: "yes" (subject identifier, enough rows, individual numeric values), "unverified" (numeric
    rows but no subject identifier: participants cannot be counted), or "no".
    """
    A = _assess()
    header, rows = table["header"], table["rows"]
    res = {"table": table["name"], "sheet": table.get("sheet"), "n_rows": len(rows), "n_columns": len(header),
           "truncated": table.get("truncated", False), "subject_column": None, "n_participants": None,
           "columns": {}, "complete_participants": 0, "group_summary_cells": 0, "individual_level": "no",
           "status": "no_mapped_columns", "reason": ""}
    # --- map columns
    subj_idx = None
    mapped: dict[str, int] = {}
    for i, h in enumerate(header):
        c = A.classify_key(h)
        if (c == "subject_id" or _ID_HEADER.match(h.strip())) and subj_idx is None:
            subj_idx = i
        elif c in A.VARIABLES and c not in mapped:
            mapped[c] = i
    # --- parse every mapped cell
    parsed: dict[str, list[dict | None]] = {}
    summary_cells = 0
    for canon, idx in mapped.items():
        col = []
        for r in rows:
            raw = r[idx] if idx < len(r) else ""
            if _PAREN_SUMMARY.match(raw or ""):
                pm = {"status": "group_summary", "number": None, "unit": None, "raw": raw}
            else:
                pm = A.parse_measurement(canon, header[idx], raw)
            if pm["status"] == "group_summary":
                summary_cells += 1
            col.append(pm)
        parsed[canon] = col
        counts: dict[str, int] = defaultdict(int)
        for pm in col:
            counts[pm["status"]] += 1
        units = sorted({pm["unit"] for pm in col if pm["status"] == "ok" and pm["unit"]})
        res["columns"][canon] = {"column": header[idx], "n_usable": counts["ok"], "unit": "/".join(units) or None,
                                 "status_counts": dict(counts)}
    res["group_summary_cells"] = summary_cells
    if not mapped:
        # "Table 1" layout: variables down the first column, group summaries across. That is a summary table.
        labelled = [r for r in rows if r and A.classify_key(r[0]) in A.VARIABLES]
        cells = [c for r in labelled for c in r[1:] if c.strip()]
        n_sum = sum(1 for c in cells if _PAREN_SUMMARY.match(c) or A.parse_measurement("bmi", "", c)["status"] == "group_summary")
        if labelled and cells and n_sum / len(cells) >= 0.2:
            res["group_summary_cells"] = n_sum
            res["status"] = "summary_table"
            res["reason"] = "variables are listed down the first column with group summaries (mean ± SD, mean (SD)) beside them"
            return res
        res["reason"] = "no column matches a variable this skill reads (BMI, lipids, glucose, insulin, clamp outcome, Si)"
        return res
    n_cells = sum(len(c) for c in parsed.values())
    if summary_cells and summary_cells / max(1, n_cells) >= 0.2:
        res["status"], res["reason"] = "summary_table", "values are group summaries (mean ± SD, mean (SD), ranges), not individual measurements"
        return res
    if not any(c["n_usable"] for c in res["columns"].values()):
        # Matching a name is not measuring the variable: "Glucose (179.0 / 89.0)" in a metabolomics matrix is an LC-MS
        # transition with unitless relative abundances. Units are never guessed (module docstring).
        named = ", ".join(c["column"] for c in res["columns"].values())
        res["status"] = "no_usable_values"
        res["reason"] = (f"columns matching a variable were found ({named}) but none holds a numeric value with a "
                         "recognised unit")
        return res
    if len(rows) < min_participants:
        res["status"], res["reason"] = "too_few_rows", f"{len(rows)} row(s); at least {min_participants} are needed"
        return res
    # --- subjects
    subjects = None
    if subj_idx is not None:
        subjects = [(r[subj_idx].strip() if subj_idx < len(r) else "") for r in rows]
        if any(s.lower() in _MISSING for s in subjects):
            subjects = None
        else:
            res["subject_column"] = header[subj_idx]
    if subjects is None:
        res["individual_level"] = "unverified"
        res["status"] = "individual_no_subject_id"
        res["reason"] = ("numeric per-row values but no subject identifier on every row; participants are never "
                         "inferred from rows")
        return res
    res["n_participants"] = len(set(subjects))
    if res["n_participants"] < min_participants:
        res["status"], res["reason"] = "too_few_rows", f"{res['n_participants']} participant(s); at least {min_participants} are needed"
        return res
    res["individual_level"] = "yes"
    by_pid: dict[str, list[int]] = defaultdict(list)
    for i, s in enumerate(subjects):
        by_pid[s].append(i)
    complete = [p for p, ix in by_pid.items()
                if all(v in parsed and any(parsed[v][i]["status"] == "ok" for i in ix) for v in need)]
    res["complete_participants"] = len(complete)
    if len(complete) >= min_participants:
        res["status"], res["reason"] = "individual_complete", f"{len(complete)} participant(s) have every required variable with units"
    else:
        missing = [v for v in need if v not in parsed]
        res["status"] = "individual_partial"
        res["reason"] = ("columns not found: " + ", ".join(missing) if missing
                         else f"only {len(complete)} participant(s) have every required variable with a usable value and unit")
    return res

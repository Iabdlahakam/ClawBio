"""iem_indices.py: which variables an index needs, read from insulin-index-review's indices.json.

Nothing here knows what SPISE or HOMA-IR are. The variable list for every index is read from the
`variables` of that index in `indices.json`, so a new index or a corrected formula in
insulin-index-review changes this skill without a code edit.

Public surface:
    load_indices, validate_indices, default_indices, get_index, requirements,
    available_analyses, parse_analysis, reference_label, CANONICAL
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent.parent
_IIR_SCRIPT = _REPO / "skills" / "insulin-index-review" / "insulin_index_review.py"

# Canonical variables this skill can read from sample annotations or tables.
CANONICAL = ("bmi", "triglycerides", "hdl_cholesterol", "fasting_glucose", "fasting_insulin")

# indices.json variable symbols -> canonical variable. Symbols are the ones insulin-index-review prints;
# a symbol that is ambiguous (I, G: "basal or at 2 h") or an OGTT time-course value is deliberately absent.
_SYMBOLS = {"BMI": "bmi", "TG": "triglycerides", "HDL_C": "hdl_cholesterol",
            "FPG": "fasting_glucose", "G0": "fasting_glucose", "I0": "fasting_insulin"}
_NAME_RULES = [
    ("bmi", re.compile(r"^body mass index$|^bmi$", re.I)),
    ("triglycerides", re.compile(r"^(?:fasting )?triglycerides?\b", re.I)),
    ("hdl_cholesterol", re.compile(r"^(?:fasting )?hdl\b", re.I)),
    ("fasting_glucose", re.compile(r"^fasting (?:plasma )?glucose\b", re.I)),
    ("fasting_insulin", re.compile(r"^fasting (?:plasma |serum )?insulin\b", re.I)),
]
_REFERENCES = {
    "clamp": "hyperinsulinemic-euglycemic clamp (reference standard)",
    "fsivgtt": "FSIVGTT / minimal-model Si (SECONDARY reference, not a clamp)",
}


def map_variable(symbol: str, name: str = "") -> str | None:
    """Canonical variable for an indices.json variable, or None (with a reason from `unmapped_reason`)."""
    if symbol in _SYMBOLS:
        return _SYMBOLS[symbol]
    for canon, rx in _NAME_RULES:
        if rx.search(name or ""):
            return canon
    return None


def _unmapped_reason(symbol: str, name: str) -> str:
    n = (name or "").lower()
    if "ogtt" in n or "min of the" in n:
        return "OGTT time-course value: not read from GEO sample fields or tables by this skill"
    if "basal or at 2" in n or symbol in {"I", "G"}:
        return "ambiguous timing (basal or 2 h): cannot be matched to a single column"
    return "not a variable this skill can read from sample annotations or tables"


# --------------------------------------------------------------------------- loading
def validate_indices(doc) -> dict:
    if not isinstance(doc, dict):
        raise ValueError("indices.json must be a JSON object")
    idxs = doc.get("indices")
    if not isinstance(idxs, list) or not idxs:
        raise ValueError("indices.json has no 'indices' list (is this insulin-index-review output?)")
    for e in idxs:
        if not isinstance(e, dict) or not e.get("id") or not isinstance(e.get("variables"), list):
            raise ValueError("indices.json: every index needs an 'id' and a 'variables' list")
        for v in e["variables"]:
            if not isinstance(v, dict) or not v.get("symbol"):
                raise ValueError(f"indices.json: index '{e.get('id')}' has a variable without a 'symbol'")
    return doc


def load_indices(path) -> dict:
    p = Path(path).expanduser()
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"could not read indices.json at {p.name}: {exc}") from exc
    return validate_indices(doc)


def _meta(doc: dict, source: str) -> dict:
    return {"source": source, "schema": doc.get("schema"), "generated_by": doc.get("generated_by", ""),
            "records_retrieved": doc.get("records_retrieved", ""), "mode": doc.get("mode", ""),
            "n_indices": len(doc["indices"])}


_CACHE: dict = {}


def default_indices() -> tuple[dict, dict]:
    """indices.json when none was given: $IEM_INDICES_JSON, else insulin-index-review's offline demo output.

    The demo run reads only the files saved under that skill's examples/fixtures; it needs no network.
    """
    env = os.environ.get("IEM_INDICES_JSON")
    if env:
        doc = load_indices(env)
        return doc, _meta(doc, "IEM_INDICES_JSON")
    if "doc" not in _CACHE:
        with tempfile.TemporaryDirectory(prefix="iem_iir_") as tmp:
            proc = subprocess.run([sys.executable, "-I", str(_IIR_SCRIPT), "--demo", "--output", tmp],
                                  capture_output=True, text=True, timeout=300)
            if proc.returncode != 0:
                raise ValueError("could not generate indices.json with insulin-index-review --demo: "
                                 + proc.stderr.strip()[-300:])
            _CACHE["doc"] = load_indices(Path(tmp) / "indices.json")
    return _CACHE["doc"], _meta(_CACHE["doc"], "insulin-index-review --demo (generated offline)")


# --------------------------------------------------------------------------- lookups
def get_index(doc: dict, index_id: str) -> dict:
    for e in doc["indices"]:
        if e["id"] == index_id:
            return e
    raise ValueError(f"unknown index '{index_id}' (known: {', '.join(e['id'] for e in doc['indices'])})")


def requirements(index: dict) -> dict:
    """{"mapped": [canonical...], "mapped_symbols": [...], "unmapped": [{"symbol","name","reason"}]}."""
    mapped, symbols, unmapped = [], [], []
    for v in index["variables"]:
        c = map_variable(v["symbol"], v.get("name", ""))
        if c:
            symbols.append(v["symbol"])
            if c not in mapped:
                mapped.append(c)
        else:
            unmapped.append({"symbol": v["symbol"], "name": v.get("name", ""),
                             "reason": _unmapped_reason(v["symbol"], v.get("name", ""))})
    mapped.sort(key=CANONICAL.index)  # one stable column order in every table, whatever order indices.json lists them
    return {"mapped": mapped, "mapped_symbols": symbols, "unmapped": unmapped}


def slug(index_id: str) -> str:
    return index_id.replace("_", "-")


def available_analyses(doc: dict) -> list[str]:
    return [f"{slug(e['id'])}-vs-{ref}" for e in doc["indices"] for ref in ("clamp", "fsivgtt")]


def parse_analysis(analysis: str, doc: dict) -> tuple[dict, str]:
    """'homa-ir-vs-clamp' -> (index entry, 'clamp'). Raises ValueError for anything not in indices.json."""
    m = re.fullmatch(r"(.+)-vs-(clamp|fsivgtt)", (analysis or "").strip())
    if not m:
        raise ValueError(f"unknown analysis '{analysis}' (form: <index>-vs-clamp or <index>-vs-fsivgtt)")
    for e in doc["indices"]:
        if slug(e["id"]) == m.group(1):
            return e, m.group(2)
    raise ValueError(f"unknown analysis '{analysis}': no index '{m.group(1)}' in indices.json "
                     f"(known: {', '.join(slug(e['id']) for e in doc['indices'])})")


def reference_label(ref: str) -> str:
    return _REFERENCES[ref]

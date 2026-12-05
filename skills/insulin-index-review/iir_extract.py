"""iir_extract.py: verbatim-quote checks and conservative candidate extraction.

Nothing here interprets science. It answers two questions: "is this quote really in that text?" and
"which sentences of an abstract mention a clamp, a statistic or a sample size?". A candidate is always a whole
sentence copied from the text, so it can be checked against the source.

Public surface:
    norm, quote_in_text, sentences, parse_stats, parse_n, candidates, find_indices, INDEX_ALIASES
"""

from __future__ import annotations

import re

MIN_QUOTE_CHARS = 8

# Words after which a full stop does not end a sentence.
_ABBREV = ("i.e.", "e.g.", "vs.", "et al.", "approx.", "Fig.", "fig.", "No.", "Dr.")

# index id -> regexes that name it in text (word-boundary guarded; none of these is a formula)
INDEX_ALIASES: dict[str, list[str]] = {
    "homa_ir": [r"HOMA(?:-|\s)?IR", r"homeostasis model assessment(?: of insulin resistance)?", r"\bHOMA\b"],
    "quicki": [r"\bQUICKI\b", r"quantitative insulin sensitivity check index"],
    "matsuda_isi": [r"\bMatsuda(?:\s+(?:index|ISI))?\b"],
    "spise": [r"\bSPISE\b", r"single point insulin sensitivity estimator"],
    "tyg": [r"\bTyG(?!-)", r"triglyceride[- ]glucose index", r"product of (?:fasting )?triglycerides and glucose"],
    "tyg_bmi": [r"\bTyG-BMI\b"],
    "mets_ir": [r"\bMETS-IR\b"],
    "tg_hdl_ratio": [r"\bTG/HDL(?:-C)?\b", r"triglyceride[- ]to[- ]HDL"],
    "stumvoll": [r"\bStumvoll\b"],
    "gutt": [r"\bGutt\b", r"ISI\(0,120\)"],
    "ogis": [r"\bOGIS\b", r"oral glucose insulin sensitivity"],
    "avignon": [r"\bAvignon\b"],
}

_CLAMP = re.compile(r"clamp", re.I)
_STAT = re.compile(r"(?:\b(?:r|rs|ρ|rho|R|R2|R²|AUC|aROC|C-index)\b\s*[:=]|area under the (?:roc )?curve|correlat)", re.I)
_N_PATTERNS = [
    re.compile(r"\bn\s*=\s*(\d[\d,]*)", re.I),
    re.compile(r"\b(\d[\d,]*)\s+(?:[A-Za-z-]+\s+){0,3}(?:subjects|participants|individuals|patients|volunteers|adults|men|women|persons)\b"),
]


def norm(s: str | None) -> str:
    """Collapse all whitespace runs to one space and strip. Case, digits and symbols are kept."""
    return re.sub(r"\s+", " ", s or "").strip()


def quote_in_text(quote: str | None, text: str | None) -> bool:
    """True when the quote appears verbatim (up to whitespace) in the text and is long enough to prove anything."""
    q = norm(quote)
    return len(q) >= MIN_QUOTE_CHARS and q in norm(text)


def sentences(text: str | None) -> list[str]:
    """Split text into sentences without breaking decimals (0.78) or common abbreviations (i.e.)."""
    t = norm(text)
    if not t:
        return []
    protected = t
    for ab in _ABBREV:
        protected = protected.replace(ab, ab.replace(".", "\x00"))
    protected = re.sub(r"(\d)\.(\d)", "\\1\x00\\2", protected)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\[(\"'])", protected)
    return [p.replace("\x00", ".").strip() for p in parts if p.strip()]


def _num(s: str) -> float:
    return float(s.replace("−", "-").replace("–", "-").replace(",", ""))


def parse_stats(quote: str | None) -> list[dict]:
    """Read r / rs / rho / AUC / R2 values that sit inside the quote. Returns [] if there are none."""
    t = norm(quote)
    out: list[dict] = []
    pats = [
        ("rho", r"(?:ρ|rho)\s*[:=]\s*(-?−?\d*\.?\d+)"),
        ("Rs", r"\bRs\s*=\s*(-?\d*\.?\d+)"),
        ("r", r"\br\s*=\s*(-?\d*\.?\d+)"),
        ("AUC", r"\b(?:AUC|aROC)\s*[:=,]?\s*(?:[A-Za-z]+:)?\s*(-?\d*\.?\d+)"),
        ("R2", r"\bR2\s*(?:=|from|increased from)?\s*(-?\d*\.\d+)"),
    ]
    for name, pat in pats:
        for m in re.finditer(pat, t):
            try:
                out.append({"name": name, "value": _num(m.group(1))})
            except ValueError:
                continue
    return out


def parse_n(quote: str | None) -> int | None:
    """A sample size stated in the quote ('n = 1260', '511 Taiwanese individuals'), or None."""
    t = norm(quote)
    for pat in _N_PATTERNS:
        m = pat.search(t)
        if m:
            try:
                return int(m.group(1).replace(",", ""))
            except ValueError:
                return None
    return None


def candidates(abstract: str | None) -> list[dict]:
    """Whole sentences of an abstract that mention a clamp, a statistic or a sample size.

    Each candidate is verbatim, abstract-only, and unreviewed. No index is assigned and nothing is parsed
    beyond the numbers visible in the sentence itself.
    """
    out: list[dict] = []
    for s in sentences(abstract):
        if _CLAMP.search(s):
            out.append({"kind": "clamp", "quote": s, "scope": "abstract_only"})
        if _STAT.search(s) and parse_stats(s):
            out.append({"kind": "statistic", "quote": s, "scope": "abstract_only"})
        n = parse_n(s)
        if n is not None and n >= 5:
            out.append({"kind": "sample_size", "quote": s, "scope": "abstract_only"})
    return out


def find_indices(text: str | None) -> list[str]:
    """Index ids whose name appears in the text. Names only; no formula is read from the text."""
    t = norm(text)
    found = []
    for idx, pats in INDEX_ALIASES.items():
        if any(re.search(p, t, re.I if p.islower() or "index" in p or "assessment" in p else 0) for p in pats):
            found.append(idx)
    return found
